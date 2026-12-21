from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CHARTS_DIR = PROJECT_ROOT / "reports" / "charts"
QUALITY_DIR = PROJECT_ROOT / "reports" / "data_quality"
LOG_DIR = PROJECT_ROOT / "logs"

TABLES = ["customers", "products", "orders", "order_items"]

# Explicit data types. Adjust these mappings to match your real MySQL schema.
DTYPE_MAPS = {
    "customers": {
        "customer_id": "Int64",
        "customer_name": "string",
        "email": "string",
        "city": "string",
        "state": "string",
        "postal_code": "string",
        "registration_date": "datetime",
    },
    "products": {
        "product_id": "Int64",
        "product_name": "string",
        "category": "string",
        "unit_price": "Float64",
        "stock_quantity": "Int64",
    },
    "orders": {
        "order_id": "Int64",
        "customer_id": "Int64",
        "order_date": "datetime",
        "order_status": "string",
        "payment_method": "string",
    },
    "order_items": {
        "order_item_id": "Int64",
        "order_id": "Int64",
        "product_id": "Int64",
        "quantity": "Int64",
        "unit_price": "Float64",
    },
}

# Apply only where a business-approved rule exists.
MISSING_STRATEGIES = {
    "customers": {
        "customer_name": "unknown",
        "city": "unknown",
        "state": "unknown",
    },
    "products": {
        "product_name": "unknown",
        "category": "unknown",
    },
    "orders": {
        "order_status": "unknown",
        "payment_method": "unknown",
    },
    "order_items": {},
}

# Business keys used to identify duplicate records.
DUPLICATE_KEYS = {
    "customers": ["customer_id"],
    "products": ["product_id"],
    "orders": ["order_id"],
    "order_items": ["order_item_id"],
}

# Example standardization maps. Add mappings appropriate to your source.
CATEGORY_MAPPINGS = {
    "orders": {
        "order_status": {
            "complete": "completed",
            "delivered": "completed",
            "cancel": "cancelled",
        }
    }
}
