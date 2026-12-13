# ==========================================
# FILE: test_loading_cleaning.py
# TESTS FOR LOADING (B2) AND CLEANING (B3)
# ==========================================
from loader import load_data
from cleaner import clean_data

def test_loader_loads_correct_file():
    """Test 1 - Loader should load a correct CSV file."""
    df = load_data("solar_home_energy_raw.csv")
    assert not df.empty
    assert len(df) > 1000

def test_loader_rejects_wrong_file_type():
    """Test 2 - Loader should reject non-CSV file."""
    try:
        load_data("solar_home_energy_raw.txt")
        assert False, "Wrong file type was accepted"
    except ValueError:
        assert True

def test_cleaning_removes_missing_and_duplicates():
    """Test 3 - Cleaning should remove all missing values and duplicates."""
    df = load_data("solar_home_energy_raw.csv")
    cleaned_df = clean_data(df.copy())
    assert cleaned_df.isnull().sum().sum() == 0
    assert cleaned_df.duplicated().sum() == 0

def test_cleaning_creates_new_features():
    """Test 4 - Cleaning should create hour, month, is_daytime."""
    df = load_data("solar_home_energy_raw.csv")
    cleaned_df = clean_data(df.copy())
    assert "hour" in cleaned_df.columns
    assert "month" in cleaned_df.columns
    assert "is_daytime" in cleaned_df.columns
    assert set(cleaned_df["is_daytime"].unique()).issubset({0, 1})

def test_cleaning_fixes_solar_outliers():
    """Test 5 - Solar production should never be negative."""
    df = load_data("solar_home_energy_raw.csv")
    cleaned_df = clean_data(df.copy())
    assert (cleaned_df["solar_production_kwh"] >= 0).all()
