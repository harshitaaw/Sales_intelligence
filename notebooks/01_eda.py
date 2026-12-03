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
sales["OrderDate"] = sales["InvoiceDate"].dt.date
sales["Month"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()

print("\n== SALES DATASET ==")
print("Shape:", sales.shape)
print(sales[["Quantity", "UnitPrice", "LineRevenue"]].describe())


# summarize sale by month
monthly_sales = sales.groupby("Month", as_index=False).agg(
    Revenue=("LineRevenue", "sum"),
    Quantity=("Quantity", "sum"),
    Orders=("InvoiceNo", "nunique"),
)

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
    "Revenue": ("Monthly Revenue", "Revenue", "monthly_revenue.png"),
    "Quantity": ("Monthly Quantity Sold", "Quantity", "monthly_quantity.png"),
    "Orders": ("Monthly Number of Orders", "Orders", "monthly_orders.png"),
}

for column, (title, y_label, filename) in charts.items():
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly_sales["Month"], monthly_sales[column], marker="o")
    ax.set_title(title)
    ax.set_xlabel("Month")
    ax.set_ylabel(y_label)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(figures_dir / filename, dpi=150)
    plt.show()
    plt.close(fig)