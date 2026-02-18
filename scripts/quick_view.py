# scripts/quick_view.py (updated to use the loader function)

from pathlib import Path
from src.simple_loader import load_prices_csv
import pandas as pd

csv_path = "/Users/david/CODE/hf_course/hf-quant-project-01/data/raw/aapl_us_d.csv"

df = pd.read_csv(csv_path)

# Load all tickers:
df_all = load_prices_csv(csv_path)
print("All tickers:")
print(df_all.head())
