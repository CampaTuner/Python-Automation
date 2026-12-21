import pandas as pd
from src.database import get_engine

def extract_table(table_name, engine=None):
    """
    Extract one table. table_name should come from a trusted configuration,
    not directly from untrusted user input.
    """
    if not table_name.replace("_", "").isalnum():
        raise ValueError("Invalid table name.")

    owns_engine = engine is None
    engine = engine or get_engine()
    try:
        return pd.read_sql_table(table_name, con=engine)
    finally:
        if owns_engine:
            engine.dispose()

def extract_tables(table_names):
    engine = get_engine()
    try:
        return {
            table: pd.read_sql_table(table, con=engine)
            for table in table_names
        }
    finally:
        engine.dispose()
