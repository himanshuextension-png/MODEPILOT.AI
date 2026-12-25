
from pathlib import Path
from io import BytesIO
import json

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def profile_csv(file_bytes: bytes) -> dict:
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


def list_datasets() -> list:
    datasets = []

    for file_path in UPLOAD_DIR.glob("*.csv"):
        try:
            profile = profile_csv(file_path.read_bytes())

            datasets.append({
                "dataset_id": file_path.stem,
                "stored_filename": file_path.name,
                "profile": profile
            })

        except (ValueError, UnicodeDecodeError, pd.errors.ParserError):
            continue

    return datasets


def get_dataset_details(file_path: Path) -> dict:
    dataframe = pd.read_csv(file_path)

    preview = json.loads(
        dataframe.head(10).to_json(orient="records")
    )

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
            for column, count in dataframe.isnull().sum().items()
        },
        "duplicate_rows": int(dataframe.duplicated().sum()),
        "numerical_columns": dataframe.select_dtypes(
            include="number"
        ).columns.tolist(),
        "categorical_columns": dataframe.select_dtypes(
            include=["object", "category", "bool"]
        ).columns.tolist(),
        "statistics": json.loads(
            dataframe.describe(include="all").to_json()
        ),
        "preview": preview
    }

