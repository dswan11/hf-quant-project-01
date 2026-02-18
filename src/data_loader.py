# src/data_loader.py
#
# Advanced version of the price loader.
# Refactors the simple function into:
# - PriceFileConfig (from config.py)
# - PriceQuery (below)
# - PriceDataLoader class

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import pandas as pd

from .config import PriceFileConfig, RAW_DATA_DIR

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PriceQuery:
    """Describe how we want to filter the price data."""
    ticker: Optional[str] = None
    start_date: Optional[str] = None  # "YYYY-MM-DD"
    end_date: Optional[str] = None    # "YYYY-MM-DD"


class PriceDataLoader:
    """Load and validate daily price data from CSV files."""

    REQUIRED_COLUMNS = {"open", "high", "low", "close", "volume"}

    def __init__(self, config: PriceFileConfig) -> None:
        self._config = config

    def load_prices(self, query: Optional[PriceQuery] = None) -> pd.DataFrame:
        """Main entry point: load and filter price data."""
        query = query or PriceQuery()

        raw_df = self._read_csv(self._config.path)
        self._validate_columns(raw_df)

        df = self._parse_dates(raw_df, self._config.date_column)
        df = self._apply_filters(df, self._config, query)

        logger.info(
            "Loaded %d rows for ticker=%s from %s to %s",
            len(df),
            query.ticker or "ALL",
            df.index.min(),
            df.index.max(),
        )

        return df

    def _read_csv(self, path) -> pd.DataFrame:
        """Read a CSV file into a DataFrame."""
        try:
            return pd.read_csv(path)
        except FileNotFoundError as exc:
            msg = f"Price file not found at {path}"
            logger.error(msg)
            raise FileNotFoundError(msg) from exc

    def _validate_columns(self, df: pd.DataFrame) -> None:
        """Ensure the DataFrame contains the columns we expect."""
        lower_cols = {col.lower() for col in df.columns}
        missing = self.REQUIRED_COLUMNS - lower_cols
        if missing:
            msg = f"Missing required columns: {missing}"
            logger.error(msg)
            raise ValueError(msg)

    def _parse_dates(self, df: pd.DataFrame, date_column: str) -> pd.DataFrame:
        """Parse the date column and set it as an index."""
        if date_column not in df.columns:
            msg = f"Expected date column '{date_column}' not found"
            logger.error(msg)
            raise ValueError(msg)

        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column], utc=True, errors="coerce")

        if df[date_column].isna().any():
            msg = "Some rows have invalid dates after parsing"
            logger.error(msg)
            raise ValueError(msg)

        df = df.set_index(date_column).sort_index()
        return df

    def _apply_filters(
        self,
        df: pd.DataFrame,
        config: PriceFileConfig,
        query: PriceQuery,
    ) -> pd.DataFrame:
        """Filter by ticker and date range according to the query."""
        filtered = df

        if config.ticker_column in filtered.columns and query.ticker is not None:
            filtered = filtered[filtered[config.ticker_column] == query.ticker]

        if query.start_date is not None:
            start = self._parse_date_string(query.start_date, "start_date")
            filtered = filtered[filtered.index >= start]

        if query.end_date is not None:
            end = self._parse_date_string(query.end_date, "end_date")
            filtered = filtered[filtered.index <= end]

        return filtered

    @staticmethod
    def _parse_date_string(date_str: str, field_name: str) -> datetime:
        """Parse a YYYY-MM-DD date string into a datetime."""
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError as exc:
            msg = f"Invalid {field_name} value: {date_str!r}. Expected YYYY-MM-DD."
            logger.error(msg)
            raise ValueError(msg) from exc


if __name__ == "__main__":
    # Example usage when running:
    #   python -m src.data_loader

    from pathlib import Path

    logging.basicConfig(level=logging.INFO)

    config = PriceFileConfig(path=RAW_DATA_DIR / "prices.csv")
    loader = PriceDataLoader(config)

    # Example 1: load everything
    df_all = loader.load_prices()
    print("All data:")
    print(df_all.head())

    # Example 2: load SPY in 2020
    query = PriceQuery(ticker="SPY", start_date="2020-01-01", end_date="2020-12-31")
    df_spy = loader.load_prices(query)
    print("\nSPY 2020:")
    print(df_spy.head())

