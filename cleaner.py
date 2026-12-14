# ==========================================
# FILE: cleaner.py
# B3 - DATA CLEANING MODULE
# Member 1 - Data Cleaning
# ==========================================
import pandas as pd

def check_missing_values(df):
    """Step 1 - Check missing values in each column."""
    print("Missing Values:")
    print(df.isnull().sum())
    return df.isnull().sum()

def handle_missing_values(df):
    """Step 2 - Fill missing values with median / mode."""
    # Numeric columns -> fill with median (safe from outliers)
    for col in df.select_dtypes(include="number").columns:
        df[col] = df[col].fillna(df[col].median())
    # Categorical columns -> fill with mode (most common value)
    for col in ["weather_condition", "day_type"]:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].mode()[0])
    return df

def remove_duplicates(df):
    """Step 3 - Remove duplicate rows."""
    before = len(df)
    df = df.drop_duplicates()
    print(f"Duplicates removed: {before - len(df)}")
    print(f"Shape after duplicates: {df.shape}")
    return df

def fix_data_types(df):
    """Step 4 - Fix incorrect data types and create new features."""
    # Convert timestamp from string to datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    # Create hour and month from timestamp
    df["hour"] = df["timestamp"].dt.hour
    df["month"] = df["timestamp"].dt.month
    # Create is_daytime: 1 = Day (6 to 18), 0 = Night
    df["is_daytime"] = ((df["hour"] >= 6) & (df["hour"] <= 18)).astype(int)
    return df

def clean_categorical_values(df):
    """Step 5 - Clean messy categorical values."""
    # weather_condition: 'SUNNY', 'Sunny', 'sunny ' -> 'sunny'
    df["weather_condition"] = df["weather_condition"].astype(str).str.strip().str.lower().str.replace(" ", "_")
    # day_type: make all lowercase
    df["day_type"] = df["day_type"].astype(str).str.strip().str.lower()
    return df

def fix_outliers(df):
    """Step 6 - Fix outliers in solar production."""
    # Solar production cannot be negative, so replace negatives with 0
    df["solar_production_kwh"] = df["solar_production_kwh"].clip(lower=0)
    return df

def remove_unnecessary_columns(df):
    """Step 7 - Remove unnecessary columns."""
    # timestamp is no longer needed because hour / month / is_daytime are created
    if "timestamp" in df.columns:
        df = df.drop(columns=["timestamp"])
    return df

def encode_categorical(df):
    """Step 8 - Categorical Encoding."""
    # day_type: weekday = 0, weekend = 1
    # weather_condition is kept clean here for EDA.
    # One-hot encoding will be applied in Modelling (B4) if needed.
    df["day_type"] = df["day_type"].map({"weekday": 0, "weekend": 1})
    return df

def clean_data(df):
    """Main Function - Run all cleaning steps in order."""
    check_missing_values(df)
    df = handle_missing_values(df)
    df = remove_duplicates(df)
    df = fix_data_types(df)
    df = clean_categorical_values(df)
    df = fix_outliers(df)
    df = remove_unnecessary_columns(df)
    df = encode_categorical(df)
    print(f"Final Shape: {df.shape}")
    print(f"Final Missing Values: {int(df.isnull().sum().sum())}")
    print("Cleaning completed successfully.")
    return df

def save_cleaned_data(df, output_path="solar_data_clean.csv"):
    """Save cleaned data to file."""
    df.to_csv(output_path, index=False)
    print(f"Cleaned data saved to: {output_path}")
