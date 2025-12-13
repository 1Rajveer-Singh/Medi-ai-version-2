from fastapi import APIRouter, HTTPException
from pathlib import Path
import os
from typing import List

router = APIRouter(
    prefix="/api/v1/imaging",
    tags=["imaging"]
)

# Define the path to the DATA directory (relative to backend/routers/...)
# backend/routers/imaging.py -> backend/ -> root/ -> DATA/
DATA_DIR = Path(__file__).parent.parent.parent / "DATA"

@router.get("/files", response_model=List[str])
async def list_imaging_files():
    """
    List all DICOM files in the DATA directory.
    """
    if not DATA_DIR.exists():
        raise HTTPException(status_code=404, detail="Imaging data directory not found")
    
    files = []
    for file_path in DATA_DIR.glob("*.dcm"):
        files.append(file_path.name)
    
    # Also look for other common medical image formats if needed
    # for file_path in DATA_DIR.glob("*.png"):
    #     files.append(file_path.name)
        
    return sorted(files)
