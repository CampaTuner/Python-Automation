import re
import numpy as np
import pandas as pd

NULL_TOKENS = {"", "na", "n/a", "null", "none", "nan", "missing", "-", "?"}

def clean_column_names(df):
    df = df.copy()
    names = []
    for col in df.columns:
        name = re.sub(r"\W+", "_", str(col).strip().lower()).strip("_")
        names.append(name or "unnamed_column")
    # Make duplicate normalized names unique.
    counts = {}
    unique_names = []
    for name in names:
        counts[name] = counts.get(name, 0) + 1
        unique_names.append(name if counts[name] == 1 else f"{name}_{counts[name]}")
    df.columns = unique_names
    return df

def clean_text(df):
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        series = df[col].astype("string").str.strip()
        series = series.str.replace(r"\s+", " ", regex=True)
        df[col] = series.mask(series.str.lower().isin(NULL_TOKENS), pd.NA)
    return df

def replace_infinite_values(df):
    df = df.copy()
    numeric_cols = df.select_dtypes(include="number").columns
    if len(numeric_cols):
        df[numeric_cols] = df[numeric_cols].replace([np.inf, -np.inf], np.nan)
    return df

def convert_datatypes(df, dtype_map=None):
    df = df.copy()
    for col, dtype in (dtype_map or {}).items():
        if col not in df.columns:
            print(f"[WARNING] Column '{col}' not found; skipped datatype conversion.")
            continue
        try:
            if dtype in ("datetime", "date"):
                df[col] = pd.to_datetime(df[col], errors="coerce")
            elif dtype in ("int", "Int64"):
                df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
            elif dtype in ("float", "Float64"):
                df[col] = pd.to_numeric(df[col], errors="coerce").astype("Float64")
            elif dtype in ("string", "str"):
                df[col] = df[col].astype("string")
            elif dtype == "boolean":
                mapping = {
                    "true": True, "false": False, "yes": True,
                    "no": False, "1": True, "0": False
                }
                df[col] = df[col].astype("string").str.lower().map(mapping).astype("boolean")
            elif dtype == "category":
                df[col] = df[col].astype("category")
            else:
                df[col] = df[col].astype(dtype)
        except (ValueError, TypeError) as exc:
            print(f"[WARNING] Could not convert '{col}' to {dtype}: {exc}")
    return df

def standardize_categories(df, mappings=None):
    df = df.copy()
    for col, mapping in (mappings or {}).items():
        if col in df.columns:
            normalized = df[col].astype("string").str.strip().str.lower()
            df[col] = normalized.replace(mapping)
    return df

def remove_duplicates(df, subset=None):
    df = df.copy()
    before = len(df)
    df = df.drop_duplicates(subset=subset, keep="first")
    print(f"Duplicate rows removed: {before - len(df)}")
    return df

def handle_missing_values(df, strategies=None):
    """
    Supported strategies: mean, median, mode, zero, unknown, drop,
    ffill, bfill. Choose strategies per column after business review.
    """
    df = df.copy()
    for col, strategy in (strategies or {}).items():
        if col not in df.columns:
            print(f"[WARNING] Missing-value column '{col}' not found.")
            continue

        if strategy in ("mean", "median"):
            numeric = pd.to_numeric(df[col], errors="coerce")
            fill_value = numeric.mean() if strategy == "mean" else numeric.median()
            if pd.notna(fill_value):
                df[col] = numeric.fillna(fill_value)
        elif strategy == "mode":
            modes = df[col].mode(dropna=True)
            if not modes.empty:
                df[col] = df[col].fillna(modes.iloc[0])
        elif strategy == "zero":
            df[col] = df[col].fillna(0)
        elif strategy == "unknown":
            df[col] = df[col].fillna("Unknown")
        elif strategy == "drop":
            df = df.dropna(subset=[col])
        elif strategy == "ffill":
            df[col] = df[col].ffill()
        elif strategy == "bfill":
            df[col] = df[col].bfill()
        else:
            raise ValueError(f"Unsupported missing-value strategy: {strategy}")
    return df

def handle_outliers(df, columns=None, method="cap", factor=1.5):
    """IQR-based outlier handling. Use only after business review."""
    df = df.copy()
    columns = columns or df.select_dtypes(include="number").columns.tolist()
    for col in columns:
        if col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
            continue
        q1, q3 = df[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        if pd.isna(iqr) or iqr == 0:
            continue
        lower, upper = q1 - factor * iqr, q3 + factor * iqr
        if method == "cap":
            df[col] = df[col].clip(lower, upper)
        elif method == "remove":
            df = df[df[col].isna() | df[col].between(lower, upper)]
        elif method == "none":
            continue
        else:
            raise ValueError("method must be 'cap', 'remove', or 'none'")
    return df

def clean_data(
    df, dtype_map=None, missing_strategies=None, category_mappings=None,
    duplicate_subset=None, outlier_columns=None, outlier_method="none"
):
    """Run the configured cleaning sequence for one DataFrame."""
    df = clean_column_names(df)
    df = clean_text(df)
    df = replace_infinite_values(df)
    df = convert_datatypes(df, dtype_map)
    df = standardize_categories(df, category_mappings)
    df = remove_duplicates(df, duplicate_subset)
    df = handle_missing_values(df, missing_strategies)
    if outlier_method != "none":
        df = handle_outliers(df, outlier_columns, outlier_method)
    return df

def data_quality_report(df):
    return pd.DataFrame({
        "data_type": df.dtypes.astype(str),
        "missing_count": df.isna().sum(),
        "missing_percent": (df.isna().mean() * 100).round(2),
        "unique_count": df.nunique(dropna=True),
    }).rename_axis("column").reset_index()
