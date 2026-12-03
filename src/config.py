from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
INTERIM_DATA_DIR = DATA_DIR / "interim"

DATASET_PATH = RAW_DATA_DIR / "Online Retail.xlsx"
PROCESSED_DATASET_PATH = PROCESSED_DATA_DIR / "Online Retail - cleaned.xlsx"

MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"
FIGURE_DIR = REPORT_DIR / "figures"
EXPORT_DIR = REPORT_DIR / "exports"
