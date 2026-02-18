from pathlib import Path
from typing import Optional

import pandas as pd


def load_prices_csv(
    path: Path,
    date_column: str = "Date",          # default now matches Stooq
    ticker: Optional[str] = None,
) -> pd.DataFrame:
    """Load a CSV file of daily prices into a pandas DataFrame.

    Args:
        path: Where the CSV file is located on disk.
        date_column: Name of the date column in the CSV (e.g. 'Date' for Stooq).
        ticker: If given and a ticker column exists, filter to that symbol.

    Returns:
        A DataFrame indexed by datetime, sorted ascending.
    """
    df = pd.read_csv(path)

    # Make a mapping of lowercase column name -> actual name, for case-insensitive lookup
    lower_to_actual = {col.lower(): col for col in df.columns}

    date_key = date_column.lower()
    if date_key not in lower_to_actual:
        raise ValueError(f"Expected a '{date_column}' column in {path}, found {list(df.columns)}")

    # Use the actual column name from the file
    actual_date_col = lower_to_actual[date_key]

    # Parse dates; your Stooq file uses 'YYYY-MM-DD', which pandas handles fine
    df[actual_date_col] = pd.to_datetime(df[actual_date_col], utc=True, errors="raise")

    # Optional ticker filtering only if a ticker-like column exists
    if ticker is not None:
        # Look for a column named 'ticker' (any case)
        if "ticker" in lower_to_actual:
            ticker_col = lower_to_actual["ticker"]
            df = df[df[ticker_col] == ticker]
        else:
            # No ticker column present; ignore the ticker filter
            pass

    df = df.set_index(actual_date_col).sort_index()

    return df
