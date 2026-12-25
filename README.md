# Solar Home Energy Analyzer
A data analytics app that cleans smart-home solar data, analyses it and predicts
solar production (kWh) from the weather. Lab 14 - AI Mini Project

## Dataset
- Name: solar_home_energy_raw.csv
- 8,785 rows, 15 columns (missing values, duplicates, wrong labels and outliers)

## Project structure
File - Purpose 
| `loader.py` | B2: `Dataset` class, file loading and validation |
| `cleaner.py` | B3: `Cleaner` class (uses `Dataset`), cleaning and encoding |
| `B4_analysis.py` | B4: `Analyzer` class, statistics, correlation, outliers |
| `B5_pipeline.py` | B5: end-to-end pipeline function |
| `B6_model.py` | B6: `ModelTrainer` (Scikit-learn Random Forest) |
| `app.py` | F1-F6: Streamlit frontend, calls the backend modules |
| `story.py` | Frontend helper: scroll-animated "solar day" shown in the first tab |
| `test_*.py` | Tests (run with `python -m pytest`) |
| `01_data_cleaning.ipynb`, `02_analysis_and_pipeline.ipynb` | Notebooks used while developing |

## How to run
pip install -r requirements.txt
streamlit run app.py
python -m pytest

## Team and work division
Zohra Manahil - Loader, cleaner (B1-B3)
Minahil Sajjad - Analysis, pipeline, model (B4-B6)
Hurmat Amin - Streamlit frontend, README (F1-F6) 

# Live app:
https://solar-plant-performance-monitor.streamlit.app/

## AI tool declaration
AI assistance was used for guidance, code review and help
