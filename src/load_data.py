import pandas as pd

from src.config import PROCESSED_DATASET_PATH


REQUIRED_COLUMNS = (
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
)


def load_sales_data() -> pd.DataFrame:
    if not PROCESSED_DATASET_PATH.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {PROCESSED_DATASET_PATH}")

    df = pd.read_excel(PROCESSED_DATASET_PATH)
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(
            "Dataset is missing required columns: " + ", ".join(missing_columns)
        )

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="raise")
    return df


if __name__ == "__main__":
    sales_data = load_sales_data()
    print("Dataset loaded successfully!")
    print("Shape:", sales_data.shape)
    print(sales_data.head())
