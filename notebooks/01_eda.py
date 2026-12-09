from pathlib import Path
import sys
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.load_data import load_sales_data

df = load_sales_data()

print(df.shape)
print(df.head())
print(df.dtypes)
print(df.isna().sum())
print(df["TransactionType"].value_counts())
print(df["PriceStatus"].value_counts())


sales = df.loc[
    (df["TransactionType"] == "Sale") &
    (df["PriceStatus"] == "OK")
].copy()

sales["CustomerID"] = sales["CustomerID"].astype("Int64")
sales["Month"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()

print("\n== SALES DATASET ==")
print("Shape:", sales.shape)
print(sales[["Quantity", "UnitPrice", "LineRevenue"]].describe())


# summarize sale by month
monthly_sales = sales.groupby("Month", as_index=False).agg(
    Revenue=("LineRevenue", "sum"),
    Quantity=("Quantity", "sum"),
    # Each invoice can span multiple product rows, so count distinct invoices.
    Orders=("InvoiceNo", "nunique"),
)
monthly_sales = monthly_sales.sort_values("Month").reset_index(drop=True)

print("\n MONTHLY SALES SUMMARY ")
print(monthly_sales.to_string(index=False))

# Prepare output folders before saving daily and monthly results.
exports_dir = PROJECT_ROOT / "reports" / "exports"
exports_dir.mkdir(parents=True, exist_ok=True)
figures_dir = PROJECT_ROOT / "reports" / "figures"
figures_dir.mkdir(parents=True, exist_ok=True)

monthly_sales.to_csv(exports_dir / "monthly_sales.csv", index=False)

daily_sales = sales.groupby(
    sales["InvoiceDate"].dt.normalize()
).agg(
    Revenue=("LineRevenue", "sum"),
    Quantity=("Quantity", "sum"),
    Orders=("InvoiceNo", "nunique"),
).reset_index(names="OrderDate")

print("\n== DAILY SALES SUMMARY ==")
print(daily_sales.head(10).to_string(index=False))

# Save the daily numbers
daily_sales.to_csv(exports_dir / "daily_sales_summary.csv", index=False)

# Plot daily revenue
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(daily_sales["OrderDate"], daily_sales["Revenue"])
ax.set_title("Daily Revenue")
ax.set_xlabel("Date")
ax.set_ylabel("Revenue")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(figures_dir / "daily_revenue.png", dpi=150)
plt.show()
plt.close(fig)
# Summarize sales by product code
product_sales = sales.groupby("StockCode", as_index=False).agg(
    Description=("Description", "first"),
    Revenue=("LineRevenue", "sum"),
    Quantity=("Quantity", "sum"),
    Orders=("InvoiceNo", "nunique"),
)

product_sales["ProductLabel"] = (
    product_sales["StockCode"].astype(str)
    + " - "
    + product_sales["Description"].fillna("Unknown").astype(str).str[:40]
)

# Save 
product_sales = product_sales.sort_values("Revenue", ascending=False)
product_sales.to_csv(exports_dir / "product_sales_summary.csv", index=False)

print("\n== TOP 10 PRODUCTS BY REVENUE ==")
print(
    product_sales[["StockCode", "Description", "Revenue", "Quantity", "Orders"]]
    .head(10)
    .to_string(index=False)
)

# Use one clear visual style across the ranking charts.
FIG_BG = "#F7F9FC"
TEXT = "#18313F"
MUTED = "#637381"
GRID = "#DDE6ED"
TEAL = "#087F8C"
BLUE = "#4263EB"
GOLD = "#E09F3E"


def style_ranking_axis(ax, title, xlabel, values, color, formatter):
    bars = ax.barh(values.index, values.values, color=color, height=0.68)
    ax.set_title(title, loc="left", fontsize=16, fontweight="bold", color=TEXT, pad=16)
    ax.set_xlabel(xlabel, color=MUTED, labelpad=10)
    ax.set_ylabel("")
    ax.set_facecolor(FIG_BG)
    ax.set_xlim(0, max(values.max() * 1.2, 1))
    ax.xaxis.set_major_formatter(FuncFormatter(formatter))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", colors=MUTED, length=0, labelsize=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    labels = [formatter(value, None) for value in values.values]
    ax.bar_label(bars, labels=labels, padding=7, fontsize=9, color=TEXT, fontweight="bold")


# Top products by revenue
top_by_revenue = product_sales.nlargest(10, "Revenue").sort_values("Revenue")
revenue_values = top_by_revenue.set_index("ProductLabel")["Revenue"]
fig, ax = plt.subplots(figsize=(13, 7), facecolor=FIG_BG)
style_ranking_axis(
    ax, "Products that generate the most revenue", "Revenue (£)", revenue_values,
    TEAL, lambda value, _: f"£{value:,.0f}"
)
fig.text(0.01, 0.01, "Top 10 products · ranked by total sales revenue", color=MUTED, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(figures_dir / "top_products_revenue.png", dpi=180, bbox_inches="tight", facecolor=FIG_BG)
plt.show()
plt.close(fig)

# Top products by quantity
top_by_quantity = product_sales.nlargest(10, "Quantity").sort_values("Quantity")
quantity_values = top_by_quantity.set_index("ProductLabel")["Quantity"]
fig, ax = plt.subplots(figsize=(13, 7), facecolor=FIG_BG)
style_ranking_axis(
    ax, "Products with the most units sold", "Units sold", quantity_values,
    BLUE, lambda value, _: f"{value:,.0f}"
)
fig.text(0.01, 0.01, "Top 10 products · ranked by total units sold", color=MUTED, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(figures_dir / "top_products_quantity.png", dpi=180, bbox_inches="tight", facecolor=FIG_BG)
plt.show()
plt.close(fig)
country_summary = sales.groupby("Country", as_index=False).agg(
    Revenue=("LineRevenue", "sum"),
    Quantity=("Quantity", "sum"),
    Orders=("InvoiceNo", "nunique"),
).sort_values("Revenue", ascending=False)

country_summary.to_csv(exports_dir / "country_sales_summary.csv", index=False)

print("\n== TOP COUNTRIES BY REVENUE ==")
print(country_summary.head(10).to_string(index=False))

top_countries = country_summary.nlargest(10, "Revenue").sort_values("Revenue")
country_values = top_countries.set_index("Country")["Revenue"]

fig, ax = plt.subplots(figsize=(12, 7), facecolor=FIG_BG)
style_ranking_axis(
    ax,
    "Countries generating the most revenue",
    "Revenue (£)",
    country_values,
    TEAL,
    lambda value, _: f"£{value:,.0f}",
)
fig.text(0.01, 0.01, "Top 10 countries · ranked by sales revenue", color=MUTED, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(
    figures_dir / "country_revenue.png",
    dpi=180,
    bbox_inches="tight",
    facecolor=FIG_BG,
)
plt.show()
plt.close(fig)
customer_sales = sales.dropna(subset=["CustomerID"]).copy()

customer_summary = customer_sales.groupby("CustomerID", as_index=False).agg(
    Revenue=("LineRevenue", "sum"),
    Quantity=("Quantity", "sum"),
    Orders=("InvoiceNo", "nunique"),
)

customer_summary["AverageOrderValue"] = (
    customer_summary["Revenue"] / customer_summary["Orders"]
)

customer_summary = customer_summary.sort_values("Revenue", ascending=False)

# Save
customer_summary.to_csv(exports_dir / "customer_sales_summary.csv", index=False)

print("\n== TOP 10 CUSTOMERS BY REVENUE ==")
print(customer_summary.head(10).to_string(index=False))

# Compare revenue and units for the same customers, ranked by revenue.
top_customers = customer_summary.nlargest(10, "Revenue").sort_values("Revenue")
customer_labels = top_customers["CustomerID"].astype("Int64").astype(str)
fig, (revenue_ax, quantity_ax) = plt.subplots(
    1, 2, figsize=(14, 7), sharey=True,
    gridspec_kw={"width_ratios": [1.2, 1]}, facecolor=FIG_BG
)
revenue_ax.set_yticks(range(len(top_customers)), customer_labels)
style_ranking_axis(
    revenue_ax, "Revenue", "Revenue (£)",
    pd.Series(top_customers["Revenue"].to_numpy(), index=range(len(top_customers))),
    TEAL, lambda value, _: f"£{value:,.0f}"
)
style_ranking_axis(
    quantity_ax, "Units sold", "Quantity",
    pd.Series(top_customers["Quantity"].to_numpy(), index=range(len(top_customers))),
    GOLD, lambda value, _: f"{value:,.0f}"
)
quantity_ax.tick_params(axis="y", labelleft=False)
fig.suptitle(
    "Top 10 customers: revenue and quantity", x=0.01, ha="left",
    fontsize=18, fontweight="bold", color=TEXT
)
fig.text(0.01, 0.015, "Customers ranked by revenue · both panels use the same customers", color=MUTED, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 0.94))
fig.savefig(figures_dir / "top_customers_revenue.png", dpi=180, bbox_inches="tight", facecolor=FIG_BG)
plt.show()
plt.close(fig)
# Save 
charts = {
    "Revenue": ("Monthly Revenue Performance", "Revenue", "monthly_revenue.png"),
    "Quantity": ("Monthly Quantity Sold", "Units Sold", "monthly_quantity.png"),
    "Orders": ("Monthly Order Volume", "Total Orders", "monthly_orders.png"),
}

for column, (title, y_label, filename) in charts.items():
    depth_column = "Orders" if column == "Revenue" else "Revenue"
    primary_values = monthly_sales[column] / (1_000 if column == "Revenue" else 1)
    depth_values = monthly_sales[depth_column] / (
        1_000 if depth_column == "Revenue" else 1
    )
    average_order_value = monthly_sales["Revenue"].div(
        monthly_sales["Orders"].replace(0, float("nan"))
    )
    month_positions = range(len(monthly_sales))

    fig = plt.figure(figsize=(12, 7))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(
        month_positions,
        primary_values,
        depth_values,
        color="slategray",
        linewidth=1.5,
        alpha=0.7,
    )
    points = ax.scatter(
        month_positions,
        primary_values,
        depth_values,
        c=average_order_value,
        cmap="viridis",
        s=75,
        edgecolors="white",
        linewidths=0.7,
    )

    peak_index = monthly_sales[column].idxmax()
    peak_value = primary_values.loc[peak_index]
    peak_label = f"{peak_value:,.1f}k" if column == "Revenue" else f"{peak_value:,.0f}"
    ax.text(
        peak_index,
        peak_value,
        depth_values.loc[peak_index],
        f"  Peak {y_label.lower()}: {peak_label}",
    )
    ax.set_title(title, pad=20, fontsize=14, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (thousands)" if column == "Revenue" else y_label)
    ax.set_zlabel(
        "Revenue (thousands)"
        if depth_column == "Revenue"
        else f"Total {depth_column}"
    )
    tick_positions = list(range(0, len(monthly_sales), 2))
    ax.set_xticks(tick_positions)
    ax.set_xticklabels(monthly_sales["Month"].iloc[tick_positions].dt.strftime("%b '%y"))
    ax.view_init(elev=25, azim=-55)
    colorbar = fig.colorbar(points, ax=ax, pad=0.12, shrink=0.75)
    colorbar.set_label("Average revenue per order")

    fig.tight_layout()
    fig.savefig(figures_dir / filename, dpi=150)
    plt.show()
    plt.close(fig)
