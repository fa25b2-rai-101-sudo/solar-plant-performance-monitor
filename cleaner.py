# FILE: cleaner.py
# B3 - DATA CLEANING MODULE
import logging

import pandas as pd

from loader import Dataset

logger = logging.getLogger(__name__)

TARGET = "solar_production_kwh"
MAX_SOLAR_KWH = 5  # system limit


class Cleaner:
    """Cleans the data held by a Dataset object (composition)."""

    def __init__(self, dataset):
        self.dataset = dataset
        self.df = dataset.df.copy()

    def remove_bad_target(self):
        # Drop rows where solar is missing or above the system limit
        before = len(self.df)
        self.df = self.df[self.df[TARGET] <= MAX_SOLAR_KWH].copy()
        logger.info("Rows with missing/outlier solar removed: %s",
                    before - len(self.df))

    def handle_missing_values(self):
        # Numeric columns -> median of the same hour (night stays night), categorical -> mode
        for col in self.df.select_dtypes(include="number").columns:
            hourly_median = self.df.groupby("hour")[col].transform("median")
            self.df[col] = self.df[col].fillna(hourly_median).fillna(self.df[col].median())
        for col in ["weather_condition", "day_type"]:
            self.df[col] = self.df[col].fillna(self.df[col].mode()[0])

    def remove_duplicates(self):
        before = len(self.df)
        self.df = self.df.drop_duplicates().copy()
        logger.info("Duplicates removed: %s", before - len(self.df))

    def fix_data_types(self):
        # Create hour, month and is_daytime from the timestamp
        time = pd.to_datetime(self.df["timestamp"], errors="coerce")
        self.df["hour"] = time.dt.hour
        self.df["month"] = time.dt.month
        self.df["is_daytime"] = self.df["hour"].between(6, 18).astype(int)

    def clean_categorical_values(self):
        # 'SUNNY', 'Sunny', 'sunny ' -> 'sunny'
        for col in ["weather_condition", "day_type"]:
            self.df[col] = (self.df[col].astype(str).str.strip()
                            .str.lower().str.replace(" ", "_"))

    def fix_negative_values(self):
        self.df[TARGET] = self.df[TARGET].clip(lower=0)

    def remove_unnecessary_columns(self):
        self.df = self.df.drop(columns=["timestamp"])

    def encode_categorical(self):
        # weekday = 0, weekend = 1 (weather is one-hot encoded in the model)
        self.df["day_type"] = self.df["day_type"].map({"weekday": 0, "weekend": 1})

    def clean(self):
        """Run all cleaning steps in order."""
        try:
            self.remove_bad_target()
            self.fix_data_types()
            self.handle_missing_values()
            self.remove_duplicates()
            self.clean_categorical_values()
            self.fix_negative_values()
            self.remove_unnecessary_columns()
            self.encode_categorical()
        except (KeyError, TypeError, ValueError, IndexError) as error:
            logger.error("Cleaning failed: %s", error)
            raise ValueError(f"Cleaning failed: {error}") from error
        logger.info("Cleaning completed. Final shape: %s", self.df.shape)
        return self.df


def clean_data(df):
    """Clean a raw DataFrame."""
    return Cleaner(Dataset(df=df)).clean()


def save_cleaned_data(df, output_path="solar_data_clean.csv"):
    """Save cleaned data to file."""
    df.to_csv(output_path, index=False)
    logger.info("Cleaned data saved to: %s", output_path)
