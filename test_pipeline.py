# File : test_pipeline.py
# PIPELINE TEST FOR B4, B5 AND B6

import pandas as pd
from pathlib import Path
import pytest

from B4_analysis import Analyzer
from B5_pipeline import run_pipeline
from B6_model import ModelTrainer

@pytest.fixture
def df():
    # Load thecleaned dataset for every test
    return pd.read_csv(Path(__file__).resolve().parent / "solar_data_clean.csv")

def test_pipeline(df):
    out = run_pipeline(df)
    assert not out["clean"].empty
    assert out["analyzer"].summary()["solar_kwh"] > 0
    assert out["results"]["r2"] > 0.8
    assert out["trainer"].predict(12, 6, 35, 10, "sunny") > out["trainer"].predict(0, 6, 25, 10, "sunny")

def test_analyzer_summary(df):
    s = Analyzer(df).summary()
    assert s["solar_kwh"] > 0 and s["consumption_kwh"] > 0
    assert 0 <= s["solar_used_at_home_percent"] <= 100

def test_model_metrics(df):
    results = ModelTrainer().train(df)
    assert results["mae"] < 0.2
    assert results ["r2"] > 0.8

if __name__ == "__main__":
    test_pipeline(pd.read_csv(Path(__file__).resolve().parent / "solar_data_clean.csv"))
    print("Pipeline Test Passed.")
