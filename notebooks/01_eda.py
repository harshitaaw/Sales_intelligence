from pathlib import Path
import sys
import matplotlib.pyplot as plt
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

# save table 
exports_dir = PROJECT_ROOT / "reports" / "exports"
exports_dir.mkdir(parents=True, exist_ok=True)
monthly_sales.to_csv(exports_dir / "monthly_sales.csv", index=False)

#  save separate chart for each 
figures_dir = PROJECT_ROOT / "reports" / "figures"
figures_dir.mkdir(parents=True, exist_ok=True)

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