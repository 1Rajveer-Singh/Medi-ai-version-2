"""
Image Storage Utility for Patient Profile Photos
Handles storing and retrieving images in: C:\\Users\\rkste\\Desktop\\Meadi-ai\\img
"""
import os
import shutil
from pathlib import Path
from typing import Optional, Tuple
import hashlib
from datetime import datetime
from fastapi import UploadFile, HTTPException
from PIL import Image
import io


# Base image directory
# Use relative path from project root or environment variable
PROJECT_ROOT = Path(__file__).parent.parent.parent
IMAGE_BASE_DIR = Path(os.getenv("IMAGE_STORAGE_PATH", PROJECT_ROOT / "img"))
PATIENT_PHOTOS_DIR = IMAGE_BASE_DIR / "patients"

# Image settings
MAX_IMAGE_SIZE_MB = 5
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
THUMBNAIL_SIZE = (300, 300)


def ensure_directories():
    """Ensure image directories exist"""
    IMAGE_BASE_DIR.mkdir(parents=True, exist_ok=True)
    PATIENT_PHOTOS_DIR.mkdir(parents=True, exist_ok=True)


def validate_image_file(file: UploadFile) -> Tuple[bool, Optional[str]]:
    """
    Validate uploaded image file
    
    Args:
        file: Uploaded file from FastAPI
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
    
    # Check file size (if available)
    if hasattr(file, 'size') and file.size:
        if file.size > MAX_IMAGE_SIZE_BYTES:
            return False, f"File too large. Maximum size: {MAX_IMAGE_SIZE_MB}MB"
    
    return True, None


def generate_patient_photo_filename(mrn: str, original_filename: str) -> str:
    """
    Generate unique filename for patient photo
    
    Args:
        mrn: Medical Record Number
        original_filename: Original uploaded filename
    
    Returns:
        Generated filename (e.g., MRN-2025-123456789_20251107_143025.jpg)
    """
    file_ext = Path(original_filename).suffix.lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{mrn}_{timestamp}{file_ext}"


def save_patient_photo(
    file: UploadFile,
    mrn: str,
    create_thumbnail: bool = True
) -> Tuple[str, str, Optional[str]]:
    """
    Save patient profile photo to disk
    
    Args:
        file: Uploaded image file
        mrn: Patient's Medical Record Number
        create_thumbnail: Whether to create a thumbnail version
    
    Returns:
        Tuple of (relative_url, filename, error_message)
        relative_url: Path relative to project root (e.g., "img/patients/MRN-2025-123456789.jpg")
        filename: Just the filename
        error_message: Error message if failed, None if successful
    """
    try:
        # Ensure directories exist
        ensure_directories()
        
        # Validate file
        is_valid, error_msg = validate_image_file(file)
        if not is_valid:
            return None, None, error_msg
        
        # Generate filename
        filename = generate_patient_photo_filename(mrn, file.filename)
        file_path = PATIENT_PHOTOS_DIR / filename
        
        # Read file content
        file_content = file.file.read()
        file.file.seek(0)  # Reset file pointer
        
        # Check actual file size
        if len(file_content) > MAX_IMAGE_SIZE_BYTES:
            return None, None, f"File too large. Maximum size: {MAX_IMAGE_SIZE_MB}MB"
        
        # Validate it's a real image using PIL
        try:
            img = Image.open(io.BytesIO(file_content))
            img.verify()  # Verify it's a valid image
            
            # Re-open for processing (verify closes the file)
            img = Image.open(io.BytesIO(file_content))
            
            # Convert RGBA to RGB if needed (for JPEG)
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            # Save optimized image
            img.save(file_path, quality=85, optimize=True)
            
            # Create thumbnail if requested
            if create_thumbnail:
                thumbnail_filename = f"{Path(filename).stem}_thumb{Path(filename).suffix}"
                thumbnail_path = PATIENT_PHOTOS_DIR / thumbnail_filename
                
                img_copy = img.copy()
                img_copy.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
                img_copy.save(thumbnail_path, quality=85, optimize=True)
            
        except Exception as e:
            return None, None, f"Invalid image file: {str(e)}"
        
        # Return relative URL (using forward slashes for web)
        relative_url = f"img/patients/{filename}"
        
        return relative_url, filename, None
        
    except Exception as e:
        return None, None, f"Failed to save image: {str(e)}"


def delete_patient_photo(relative_url: str) -> Tuple[bool, Optional[str]]:
    """
    Delete patient profile photo from disk
    
    Args:
        relative_url: Relative URL to the image (e.g., "img/patients/MRN-2025-123456789.jpg")
    
    Returns:
        Tuple of (success, error_message)
    """
    try:
        # Convert relative URL to file path
        file_path = IMAGE_BASE_DIR / Path(relative_url.replace('img/', ''))
        
        if not file_path.exists():
            return False, "File not found"
        
        # Delete main image
        file_path.unlink()
        
        # Delete thumbnail if exists
        thumbnail_path = file_path.parent / f"{file_path.stem}_thumb{file_path.suffix}"
        if thumbnail_path.exists():
            thumbnail_path.unlink()
        
        return True, None
        
    except Exception as e:
        return False, f"Failed to delete image: {str(e)}"


def get_patient_photo_path(relative_url: str) -> Optional[Path]:
    """
    Get full file system path for patient photo
    
    Args:
        relative_url: Relative URL (e.g., "img/patients/MRN-2025-123456789.jpg")
    
    Returns:
        Full Path object or None if not found
    """
    if not relative_url:
        return None
    
    file_path = IMAGE_BASE_DIR / Path(relative_url.replace('img/', ''))
    
    if file_path.exists():
        return file_path
    
    return None


def get_patient_photo_url(mrn: str) -> Optional[str]:
    """
    Get the photo URL for a patient by MRN
    Searches for most recent photo with that MRN
    
    Args:
        mrn: Patient's Medical Record Number
    
    Returns:
        Relative URL to photo or None if not found
    """
    try:
        ensure_directories()
        
        # Find all photos for this MRN
        photos = list(PATIENT_PHOTOS_DIR.glob(f"{mrn}_*"))
        
        if not photos:
            return None
        
        # Get most recent (by filename timestamp)
        photos.sort(reverse=True)
        most_recent = photos[0]
        
        # Return relative URL
        return f"img/patients/{most_recent.name}"
        
    except Exception:
        return None


def cleanup_old_photos(mrn: str, keep_latest: int = 1) -> int:
    """
    Clean up old photos for a patient, keeping only the most recent ones
    
    Args:
        mrn: Patient's Medical Record Number
        keep_latest: Number of most recent photos to keep
    
    Returns:
        Number of photos deleted
    """
    try:
        ensure_directories()
        
        # Find all photos for this MRN (excluding thumbnails)
        photos = [
            p for p in PATIENT_PHOTOS_DIR.glob(f"{mrn}_*")
            if '_thumb' not in p.stem
        ]
        
        if len(photos) <= keep_latest:
            return 0
        
        # Sort by filename (timestamp in filename) and keep most recent
        photos.sort(reverse=True)
        photos_to_delete = photos[keep_latest:]
        
        deleted_count = 0
        for photo in photos_to_delete:
            # Delete main photo
            photo.unlink()
            deleted_count += 1
            
            # Delete thumbnail if exists
            thumbnail = photo.parent / f"{photo.stem}_thumb{photo.suffix}"
            if thumbnail.exists():
                thumbnail.unlink()
        
        return deleted_count
        
    except Exception:
        return 0


def get_image_info(relative_url: str) -> Optional[dict]:
    """
    Get information about an image file
    
    Args:
        relative_url: Relative URL to image
    
    Returns:
        Dictionary with image info or None if not found
    """
    file_path = get_patient_photo_path(relative_url)
    
    if not file_path:
        return None
    
    try:
        stat = file_path.stat()
        
        # Get image dimensions
        with Image.open(file_path) as img:
            width, height = img.size
            format_name = img.format
        
        return {
            "filename": file_path.name,
            "size_bytes": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "width": width,
            "height": height,
            "format": format_name,
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "url": relative_url,
        }
        
    except Exception:
        return None


def get_all_patient_photos() -> list:
    """
    Get list of all patient photos in the directory
    
    Returns:
        List of dictionaries with photo information
    """
    try:
        ensure_directories()
        
        photos = []
        for photo_file in PATIENT_PHOTOS_DIR.glob("*"):
            if photo_file.is_file() and '_thumb' not in photo_file.stem:
                relative_url = f"img/patients/{photo_file.name}"
                info = get_image_info(relative_url)
                if info:
                    photos.append(info)
        
        return sorted(photos, key=lambda x: x['modified'], reverse=True)
        
    except Exception:
        return []


# Initialize directories on import
ensure_directories()
