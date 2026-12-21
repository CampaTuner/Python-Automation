import pandas as pd

def validate_not_null(df, columns):
    results = {}
    for col in columns:
        if col not in df.columns:
            results[f"{col}_exists"] = False
        else:
            results[f"{col}_not_null"] = bool(df[col].notna().all())
    return results

def validate_unique(df, columns):
    return {
        f"{col}_unique": bool(df[col].is_unique)
        for col in columns if col in df.columns
    }

def validate_positive(df, columns):
    return {
        f"{col}_positive_or_null": bool((df[col].dropna() > 0).all())
        for col in columns if col in df.columns
    }

def validate_foreign_key(child_df, child_col, parent_df, parent_col):
    if child_col not in child_df or parent_col not in parent_df:
        return False
    child_values = set(child_df[child_col].dropna())
    parent_values = set(parent_df[parent_col].dropna())
    return child_values.issubset(parent_values)

def run_project_validations(data):
    """Return a dictionary of validation outcomes for extracted/cleaned tables."""
    results = {}

    if "customers" in data:
        results["customers"] = {
            **validate_not_null(data["customers"], ["customer_id"]),
            **validate_unique(data["customers"], ["customer_id"]),
        }

    if "products" in data:
        results["products"] = {
            **validate_not_null(data["products"], ["product_id"]),
            **validate_unique(data["products"], ["product_id"]),
            **validate_positive(data["products"], ["unit_price"]),
        }

    if "orders" in data:
        results["orders"] = {
            **validate_not_null(data["orders"], ["order_id", "customer_id"]),
            **validate_unique(data["orders"], ["order_id"]),
        }
        if "customers" in data:
            results["orders"]["customer_fk_valid"] = validate_foreign_key(
                data["orders"], "customer_id",
                data["customers"], "customer_id"
            )

    if "order_items" in data:
        results["order_items"] = {
            **validate_not_null(data["order_items"], ["order_item_id", "order_id", "product_id"]),
            **validate_unique(data["order_items"], ["order_item_id"]),
            **validate_positive(data["order_items"], ["quantity", "unit_price"]),
        }
        if "orders" in data:
            results["order_items"]["order_fk_valid"] = validate_foreign_key(
                data["order_items"], "order_id", data["orders"], "order_id"
            )
        if "products" in data:
            results["order_items"]["product_fk_valid"] = validate_foreign_key(
                data["order_items"], "product_id", data["products"], "product_id"
            )

    return results
