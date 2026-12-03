# Sales Intelligence & Customer Analytics

A retail sales analytics project based on the UCI Online Retail transaction dataset. The project will progress from data profiling and documented cleaning rules to business analysis, customer analytics, machine-learning experiments, and a Streamlit dashboard.

## Project setup

The project expects the original Excel dataset at `data/raw/Online Retail.xlsx`. Keep the source file unchanged; it is excluded from Git by `.gitignore`.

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

- The raw dataset is in `data/raw/`.
- A reusable loader validates the expected columns and parses `InvoiceDate`.
- `main.py` prints a basic data profile.
- Cleaning, analysis, modelling, dashboard pages, and tests are planned next.

## Analytical note

The dataset contains transaction lines, including potential cancellations and returns. Define and document the transaction population before reporting sales KPIs. Revenue is not profit; the dataset does not include cost of goods sold.
