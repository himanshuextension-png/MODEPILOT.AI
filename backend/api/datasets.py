
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from pandas.errors import EmptyDataError, ParserError

from backend.services.dataset_service import UPLOAD_DIR, profile_csv


router = APIRouter(prefix="/datasets", tags=["Datasets"])

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    """Upload a CSV file and return its dataset profile."""

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed."
        )

    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB."
        )

    try:
        profile = profile_csv(file_bytes)
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="CSV encoding is not supported. Please use UTF-8."
        )
    except (EmptyDataError, ParserError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Could not read this CSV file. Please check its format."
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
