# src/config.py
#
# Small configuration utilities used across the project.

from pathlib import Path
from dataclasses import dataclass

# Project-wide folders (derived from this file's location).
PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]
DATA_DIR: Path = PROJECT_ROOT / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"


@dataclass(frozen=True)
class PriceFileConfig:
    """Configuration for a single price file.

    Attributes:
        path: Where the CSV file is located on disk.
        date_column: Name of the date column in the CSV.
        ticker_column: Name of the ticker/symbol column.
    """
    path: Path
    date_column: str = "date"
    ticker_column: str = "ticker"

