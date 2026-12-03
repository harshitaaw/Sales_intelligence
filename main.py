from src.load_data import load_sales_data


def main() -> None:
    df = load_sales_data()

    print("\n== FIRST 5 RECORDS ==")
    print(df.head())
    print("\n== DATASET SHAPE ==")
    print(df.shape)
    print("\n== DATASET INFO ==")
    df.info()
    print("\n== NUMERIC SUMMARY ==")
    print(df.describe())
    print("\n== MISSING VALUES ==")
    print(df.isna().sum())


if __name__ == "__main__":
    main()