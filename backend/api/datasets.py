
from uuid import uuid4, UUID
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile
from pandas.errors import EmptyDataError, ParserError

from backend.services.dataset_service import (
    UPLOAD_DIR,
    profile_csv,
    list_datasets,
    get_dataset_details
)

from backend.ml.preprocessing import clean_dataset


router = APIRouter(prefix="/datasets", tags=["Datasets"])

MAX_FILE_SIZE = 10 * 1024 * 1024

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed."
        )

    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB."
        )

    try:
        profile = profile_csv(file_bytes)

    except (UnicodeDecodeError, EmptyDataError, ParserError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Invalid or unreadable CSV file."
        )

    if profile["rows"] == 0 or profile["columns"] == 0:
        raise HTTPException(
            status_code=400,
            detail="CSV must contain at least one data row and one column."
        )

    dataset_id = str(uuid4())
    stored_filename = f"{dataset_id}.csv"

    stored_path = UPLOAD_DIR / stored_filename
    stored_path.write_bytes(file_bytes)

    return {
        "message": "Dataset uploaded successfully.",
        "dataset_id": dataset_id,
        "filename": file.filename,
        "profile": profile
    }


@router.get("/")
def get_all_datasets():

    datasets = list_datasets()

    return {
        "total_datasets": len(datasets),
        "datasets": datasets
    }


@router.get("/{dataset_id}")
def get_dataset(dataset_id: str):

    try:
        valid_id = str(UUID(dataset_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid dataset ID."
        )

    file_path = UPLOAD_DIR / f"{valid_id}.csv"

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    try:
        details = get_dataset_details(file_path)

    except (UnicodeDecodeError, EmptyDataError, ParserError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Unable to read this dataset."
        )

    return {
        "dataset_id": valid_id,
        "details": details
    }


@router.post("/{dataset_id}/preprocess")
def preprocess_dataset(dataset_id: str):

    try:
        valid_id = str(UUID(dataset_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid dataset ID."
        )

    file_path = UPLOAD_DIR / f"{valid_id}.csv"

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    try:
        dataframe = pd.read_csv(file_path)

        cleaned_dataframe, report = clean_dataset(dataframe)

        cleaned_filename = f"{valid_id}_cleaned.csv"
        cleaned_path = PROCESSED_DIR / cleaned_filename

        cleaned_dataframe.to_csv(cleaned_path, index=False)

    except (UnicodeDecodeError, EmptyDataError, ParserError, ValueError) as error:
        raise HTTPException(
            status_code=400,
            detail=f"Preprocessing failed: {str(error)}"
        )

    return {
        "message": "Dataset preprocessing completed successfully.",
        "dataset_id": valid_id,
        "cleaned_file": cleaned_filename,
        "preprocessing_report": report,
        "preview": cleaned_dataframe.head(10).to_dict(orient="records")
    }
