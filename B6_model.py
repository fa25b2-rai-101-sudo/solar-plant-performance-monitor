# File : model.py
# B6 - SCIKIT-LEARN MODEL AND METRICS MODULE

NUMERIC = ["hour", "month", "temperature_c", "cloud_cover_pct"]
FEATURES = NUMERIC + ["weather_condition"]
TARGET = "solar_production_kwh"

class ModelTrainer:
    def __init__(self, n_estimators = 100, test_size = 0.2):
        from sklearn.ensemble import RandomForestRegressor

        # Create Random Forest Regressor
        self.model = RandomForestRegressor(
            n_estimators = n_estimators, random_state = 42, n_jobs = -1
        )
        self.test_size = test_size
        self.scaler = None
        self.columns = None

    def _encode(self, df):
        import pandas as pd
        cols = [c  for c in ["weather_condition"] if c in df.columns]
        if not cols:
            return df
        return pd.get_dummies(df, columns = cols, dtype = int)

    def train(self, df):
        from sklearn.metrics import mean_absolute_error, r2_score
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler

        # Separate features and target
        X = self._encode(df[FEATURES])
        y = df[TARGET]
        self.columns = list(X.columns)

        # Split train and test sets before scaling
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size = self.test_size, random_state = 42
        )

        # Fit scaler on training numeric columns only
        self.scaler = StandardScaler().fit(X_train[NUMERIC])
        X_train = X_train.copy()
        X_test = X_test.copy()
        X_train[NUMERIC] = self.scaler.transform(X_train[NUMERIC])
        X_test[NUMERIC] = self.scaler.transform(X_test[NUMERIC])

        # Fit model and predict on test set
        self.model.fit(X_train, y_train)
        pred = self.model.predict(X_test)

        return{
            "mae": round(mean_absolute_error(y_test, pred), 3),
            "r2": round(r2_score(y_test, pred), 3),
            "y_test": y_test.reset_index(drop = True),
            "pred": pred
        }

    def predict(self, hour, month, temperature_c, cloud_cover_pct, weather_condition):
        import pandas as pd

        # Build single row DataFrame for prediction
        row = pd.DataFrame(
            [[hour, month, temperature_c, cloud_cover_pct, weather_condition]],
            columns = ["hour", "month", "temperature_c", "cloud_cover_pct", "weather_condition"]
        )
        # Align columns and scale numeric features
        row = self._encode(row).reindex(columns = self.columns, fill_value = 0)
        row[NUMERIC] = self.scaler.transform(row[NUMERIC])
        return float(self.model.predict(row)[0])