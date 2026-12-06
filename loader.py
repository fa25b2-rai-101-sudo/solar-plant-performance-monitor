# ==========================================
# FILE: loader.py
# B2 - DATA LOADING WITH VALIDATION
# Member 1 - Data Cleaning
# ==========================================
import os
import pandas as pd

# Required columns - these must be present in the file
REQUIRED_COLUMNS = [
    "timestamp",
    "weather_condition",
    "day_type",
    "solar_production_kwh"
]

def load_data(file_path):
    """Load CSV file with validation checks."""

    # 1. Check file type - only CSV is allowed
    if not file_path.endswith(".csv"):
        raise ValueError("Only CSV file is allowed.")

    # 2. Check file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # 3. Load the file
    df = pd.read_csv(file_path)

    # 4. Check file is not empty
    if df.empty:
        raise ValueError("File is empty. No data to load.")

    # 5. Check required columns are present
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    print(f"Data loaded successfully. Shape: {df.shape}")
    return df
