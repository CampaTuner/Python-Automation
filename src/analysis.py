import pandas as pd

def build_order_line_analysis(orders, order_items, products):
    """Create an order-line analytical table for EDA and Power BI."""
    lines = order_items.merge(
        products[["product_id", "product_name", "category"]],
        on="product_id", how="left", validate="many_to_one"
    )
    lines = lines.merge(
        orders[["order_id", "customer_id", "order_date", "order_status", "payment_method"]],
        on="order_id", how="left", validate="many_to_one"
    )
    lines["line_revenue"] = lines["quantity"] * lines["unit_price"]
    return lines

def revenue_by_category(order_lines):
    return (
        order_lines.groupby("category", dropna=False)["line_revenue"]
        .sum().reset_index(name="revenue")
        .sort_values("revenue", ascending=False)
    )

def monthly_revenue(order_lines):
    df = order_lines.copy()
    df["month"] = pd.to_datetime(df["order_date"]).dt.to_period("M").astype(str)
    return df.groupby("month")["line_revenue"].sum().reset_index(name="revenue")

def top_products(order_lines, n=10):
    return (
        order_lines.groupby("product_name")["line_revenue"]
        .sum().nlargest(n).reset_index(name="revenue")
    )

def customer_revenue(order_lines):
    return (
        order_lines.groupby("customer_id")["line_revenue"]
        .sum().reset_index(name="customer_revenue")
        .sort_values("customer_revenue", ascending=False)
    )
