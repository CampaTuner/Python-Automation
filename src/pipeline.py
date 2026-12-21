import logging
from config.settings import (
    TABLES, DTYPE_MAPS, MISSING_STRATEGIES, DUPLICATE_KEYS,
    CATEGORY_MAPPINGS, DATA_PROCESSED_DIR, QUALITY_DIR,
    CHARTS_DIR, LOG_DIR
)
from src.database import test_connection
from src.extraction import extract_tables
from src.cleaning import clean_data, data_quality_report
from src.validation import run_project_validations
from src.loadcsv_to_sql import load_latest_data_to_database_from_csv
from src.analysis import (
    build_order_line_analysis, revenue_by_category,
    monthly_revenue, top_products
)
from src.visualization import (
    save_revenue_by_category, save_monthly_revenue, save_top_products
)
from src.export import export_dataframes, export_quality_reports

def configure_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=LOG_DIR / "pipeline.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        force=True
    )

def run_pipeline():
    configure_logging()
    logging.info("Pipeline started.")

    if not test_connection():
        raise ConnectionError("MySQL connection test failed.")

    logging.info("MySQL connection successful.")
    load_latest_data_to_database_from_csv()


    raw_data = extract_tables(TABLES)

    cleaned_data = {}
    quality_reports = {}

    for table, df in raw_data.items():
        logging.info("Cleaning table %s with shape %s", table, df.shape)
        cleaned = clean_data(
            df,
            dtype_map=DTYPE_MAPS.get(table),
            missing_strategies=MISSING_STRATEGIES.get(table),
            category_mappings=CATEGORY_MAPPINGS.get(table),
            duplicate_subset=DUPLICATE_KEYS.get(table),
            # Outlier treatment is intentionally disabled by default.
            outlier_method="none"
        )
        cleaned_data[table] = cleaned
        quality_reports[table] = data_quality_report(cleaned)

    validation_results = run_project_validations(cleaned_data)
    logging.info("Validation results: %s", validation_results)

    # Fail visibly if core integrity checks fail.
    failed = [
        f"{table}.{check}"
        for table, checks in validation_results.items()
        for check, passed in checks.items()
        if passed is False
    ]
    if failed:
        logging.warning("Validation failures: %s", failed)
        print("WARNING — validation failures:", ", ".join(failed))
    else:
        print("All configured validation checks passed.")

    export_dataframes(cleaned_data, DATA_PROCESSED_DIR)
    export_quality_reports(quality_reports, QUALITY_DIR)

    if all(name in cleaned_data for name in ["orders", "order_items", "products"]):
        order_lines = build_order_line_analysis(
            cleaned_data["orders"],
            cleaned_data["order_items"],
            cleaned_data["products"]
        )
        export_dataframes({"order_lines": order_lines}, DATA_PROCESSED_DIR)

        category_summary = revenue_by_category(order_lines)
        month_summary = monthly_revenue(order_lines)
        product_summary = top_products(order_lines)

        export_dataframes({
            "revenue_by_category": category_summary,
            "monthly_revenue": month_summary,
            "top_products": product_summary
        }, DATA_PROCESSED_DIR)

        save_revenue_by_category(category_summary, CHARTS_DIR / "revenue_by_category.png")
        save_monthly_revenue(month_summary, CHARTS_DIR / "monthly_revenue.png")
        save_top_products(product_summary, CHARTS_DIR / "top_products.png")

    logging.info("Pipeline completed.")
    print("ETL pipeline completed successfully.")
