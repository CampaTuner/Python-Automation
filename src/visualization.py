import matplotlib
matplotlib.use("Agg")  # Allows chart export without a display.
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sns.set_theme(style="whitegrid")

def save_revenue_by_category(summary, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=summary, x="category", y="revenue", ax=ax)
    ax.set_title("Revenue by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

def save_monthly_revenue(summary, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.lineplot(data=summary, x="month", y="revenue", marker="o", ax=ax)
    ax.set_title("Monthly Revenue Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

def save_top_products(summary, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=summary, y="product_name", x="revenue", ax=ax)
    ax.set_title("Top Products by Revenue")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("Product")
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
