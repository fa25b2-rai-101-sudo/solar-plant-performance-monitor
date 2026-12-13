# File : pipeline.py
# B5 - PIPELINE MODULE

def run_pipeline(source, n_estimators = 100, save_path = "reports/cleaned_data.csv"):
    import os
    import pandas as pd
    from loader import load_data
    from cleaner import clean_data
    from B4_analysis import Analyzer
    from B6_model import ModelTrainer

    # A DataFrame is used as it is; a file path is loaded and cleaned first
    if isinstance(source, pd.DataFrame):
        df = source
    else:
        df = clean_data(load_data(source))

    # Run analysis and model training on the clean data
    analyzer = Analyzer(df)
    trainer = ModelTrainer(n_estimators = n_estimators)
    results = trainer.train(df)

    # Save the cleaned data
    if save_path:
        folder = os.path.dirname(save_path)
        if folder:
            os.makedirs(folder, exist_ok = True)
        df.to_csv(save_path, index = False)

    return{
        "clean": df,
        "analyzer": analyzer,
        "trainer": trainer,
        "results": results
    }