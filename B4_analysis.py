# File: analysis.py
# B4 - DATA ANALYSIS MODULE

APPLIANCES = [
    "fridge_kwh",
    "washing_machine_kwh",
    "dishwasher_kwh",
    "ac_kwh",
    "lighting_kwh"
]

NUMERIC =[
    "temperature_c",
    "irradiance_wm2",
    "cloud_cover_pct",
    "household_consumption_kwh",
    "solar_production_kwh",
    "grid_import_kwh",
    "grid_export_kwh"
]

class Analyzer:
    def __init__(self, df):
        # Store the dataframe 
        self.df = df.copy()
        # Create time of the day labels
        if "time_of_day" not in self.df.columns and "hour" in self.df.columns:
            import pandas as pd

            # Map hour values to time of day labels
            self.df["time_of_day"] = pd.cut(
                self.df["hour"],
                bins = [-1, 5, 11, 17, 23],
                labels = ["night", "morning", "afternoon", "evening"],
            ).astype(str)

    def describe(self):
        # Return summary statisticsfor numeric columns
        return self.df[NUMERIC].describe().round(3)

    def correlation(self):
        # Return correlation table for numeric columns
        return self.df[NUMERIC].corr().round(3)

    def outliers(self, col):
        # Return rows outside 1.5 * IQR
        q1, q3 = self.df[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        return self.df[(self.df[col] < q1 - 1.5 * iqr) | (self.df[col] > q3 + 1.5 * iqr)]

    def hourly_profile(self):
        # Return mean solar production and household consumption by hour
        return self.df.groupby("hour")[["solar_production_kwh", "household_consumption_kwh"]].mean()

    def monthly_totals(self):
        # Return monthly sum of solar production and household consumption by hour
        return self.df.groupby("month")[["solar_production_kwh", "household_consumption_kwh"]].sum()

    def appliance_by_time_of_day(self):
        # Return mean appliance energy use by time of day
        order = ["night", "morning", "afternoon", "evening"]
        return self.df.groupby("time_of_day")[APPLIANCES].mean().reindex(order)

    def summary(self):
        # Return total solar, total consumption, and solar used at home percenntage
        solar = float(self.df["solar_production_kwh"].sum())
        used = float(self.df["household_consumption_kwh"].sum())
        export = float(self.df["grid_export_kwh"].sum())
        return{
            "solar_kwh": round(solar, 1),
            "consumption_kwh": round(used, 1),
            "solar_used_at_home_percent": round(100 * (solar - export) / solar, 1) if solar else 0.0,
        }