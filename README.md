# Sales Intelligence & Customer Analytics

A retail sales analytics project based on the UCI Online Retail transaction dataset. The project will progress from data profiling and documented cleaning rules to business analysis, customer analytics, machine-learning experiments, and a Streamlit dashboard.

## Project setup

The project keeps the original Excel dataset at `data/raw/Online Retail.xlsx` and loads the cleaned workbook from `data/processed/Online Retail - cleaned.xlsx`. Keep the source file unchanged; raw data is excluded from Git by `.gitignore`.

Install dependencies from the project root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Load and validate the dataset:

```powershell
.\.venv\Scripts\python.exe -m src.load_data
```

Run the current profiling script:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Current status

- The raw dataset is in `data/raw/`; the cleaned working copy is in `data/processed/`.
- A reusable loader reads the cleaned workbook, validates the expected columns, and parses `InvoiceDate`.
- The cleaned workbook has 536,641 rows and no exact duplicate rows. `TransactionType` is populated (526,054 Sale, 9,251 Cancellation, 1,336 Return); 2,512 rows are flagged for price review.
- `main.py` prints a basic data profile.
- EDA now exports chronologically sorted monthly sales summaries and creates 3D KPI charts for revenue, quantity, and orders, with average revenue per order shown by color. Modelling, dashboard pages, and tests are planned next.

## Analytical note

The dataset contains transaction lines, including potential cancellations and returns. Define and document the transaction population before reporting sales KPIs. Revenue is not profit; the dataset does not include cost of goods sold.
