
from pathlib import Path
from io import BytesIO

import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Uploaded CSV files will be stored here
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def profile_csv(file_bytes: bytes) -> dict:
    """Read a CSV file and return its basic dataset profile."""

    dataframe = pd.read_csv(BytesIO(file_bytes))

    missing_values = dataframe.isnull().sum()

    return {
        "rows": int(dataframe.shape[0]),
        "columns": int(dataframe.shape[1]),
        "column_names": dataframe.columns.tolist(),
        "data_types": {
            column: str(dtype)
            for column, dtype in dataframe.dtypes.items()
        },
        "missing_values": {
            column: int(count)
            for column, count in missing_values.items()
        },
        "duplicate_rows": int(dataframe.duplicated().sum())
    }
