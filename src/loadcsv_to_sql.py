
import pandas as pd
from pathlib import Path
from sqlalchemy import text

from src.database import get_engine


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw CSV directory
RAW_DATA_PATH = BASE_DIR / "data" / "raw"


def load_latest_data_to_database_from_csv():

    tables = {
        "customers": {
            "file": "customers.csv",
            "primary_key": "customer_id"
        },
        "products": {
            "file": "products.csv",
            "primary_key": "product_id"
        },
        "orders": {
            "file": "orders.csv",
            "primary_key": "order_id"
        },
        "order_items": {
            "file": "order_items.csv",
            "primary_key": "order_item_id"
        }
    }

    try:

        # 1. Create SQLAlchemy engine
        engine = get_engine()

        # 2. Start database transaction
        with engine.begin() as connection:

            for table_name, config in tables.items():

                file_path = RAW_DATA_PATH / config["file"]
                primary_key = config["primary_key"]

                # 3. Check CSV file
                if not file_path.exists():
                    print(f"File not found: {file_path}")
                    continue

                # 4. Read CSV
                df = pd.read_csv(file_path)

                if df.empty:
                    print(f"No records found in {config['file']}")
                    continue

                # 5. Handle missing values
                df = df.astype(object).where(
                    pd.notna(df), None
                )

                # 6. Get CSV columns
                columns = list(df.columns)

                # 7. Generate SQL column names
                column_names = ", ".join(
                    f"`{col}`" for col in columns
                )

                # 8. Generate parameter placeholders
                placeholders = ", ".join(
                    f":{col}" for col in columns
                )

                # 9. Generate update columns
                update_columns = [
                    col for col in columns
                    if col != primary_key
                ]

                update_query = ", ".join(
                    f"`{col}` = VALUES(`{col}`)"
                    for col in update_columns
                )

                # 10. Build INSERT query
                query = f"""
                    INSERT INTO `{table_name}`
                    ({column_names})
                    VALUES ({placeholders})
                    ON DUPLICATE KEY UPDATE
                    {update_query}
                """

                # 11. Convert DataFrame into dictionaries
                records = df.to_dict(orient="records")

                # 12. Insert data into MySQL
                connection.execute(
                    text(query),
                    records
                )

                print(
                    f"SUCCESS: {len(records)} records "
                    f"loaded into {table_name}"
                )

        print(
            "\n######## DATA LOADED SUCCESSFULLY ########"
        )

    except Exception as e:

        print(f"ETL Loading Error: {e}")

