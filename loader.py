# FILE: loader.py
# B2 - DATA LOADING WITH VALIDATION
import logging
import os

import pandas as pd

logger = logging.getLogger(__name__)

# Columns used by the cleaning, analysis and model modules
REQUIRED_COLUMNS = [
    "timestamp", "temperature_c", "cloud_cover_pct", "weather_condition",
    "day_type", "fridge_kwh", "washing_machine_kwh", "dishwasher_kwh",
    "ac_kwh", "lighting_kwh", "household_consumption_kwh",
    "solar_production_kwh", "grid_import_kwh", "grid_export_kwh",
]


class Dataset:
    """Holds one dataset and knows how to load and validate it."""

    def __init__(self, file_path=None, df=None):
        self.file_path = file_path
        self.df = df

    def load(self):
        """Read the CSV file, validate it and return a DataFrame."""
        path = str(self.file_path)
        if not path.lower().endswith(".csv"):
            raise ValueError("Only CSV file is allowed.")
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")
        try:
            self.df = pd.read_csv(path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError,
                UnicodeDecodeError) as error:
            logger.error("Could not read %s: %s", path, error)
            raise ValueError(f"Could not read the CSV file: {error}") from error
        self.validate()
        logger.info("Data loaded. Shape: %s", self.df.shape)
        return self.df

    def validate(self):
        """Check that the data is not empty and has the required columns."""
        if self.df.empty:
            raise ValueError("File is empty. No data to load.")
        missing = [c for c in REQUIRED_COLUMNS if c not in self.df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")


def load_data(file_path):
    """Load a CSV file with validation checks."""
    return Dataset(file_path).load()
