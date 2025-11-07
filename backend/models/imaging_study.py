"""
Imaging Study database model for medical imaging
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, DECIMAL, Boolean
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class ImagingModality(str, enum.Enum):
    """Imaging modality enumeration"""
    CT = "CT"
    MRI = "MRI"
    XRAY = "X-Ray"
    ULTRASOUND = "Ultrasound"
    PET = "PET"
    MAMMOGRAPHY = "Mammography"
    FLUOROSCOPY = "Fluoroscopy"
    NUCLEAR_MEDICINE = "Nuclear Medicine"


class StudyStatus(str, enum.Enum):
    """Study status enumeration"""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


class ImagingStudy(Base):
    """
    Imaging Study model for DICOM and medical imaging
    """
    __tablename__ = "imaging_studies"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # DICOM Identifiers
    study_instance_uid = Column(String(100), unique=True, nullable=False, index=True)
    series_instance_uid = Column(String(100), index=True)
    accession_number = Column(String(100), index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey('patients.id', ondelete='SET NULL'), index=True)
    
    # Study Information
    modality = Column(Enum(ImagingModality), nullable=False, index=True)
    study_description = Column(Text)
    series_description = Column(Text)
    body_part_examined = Column(String(100))
    
    # Dates
    study_date = Column(DateTime, nullable=False, index=True)
    acquisition_date = Column(DateTime)
    
    # Technical Details
    number_of_images = Column(Integer, default=0)
    number_of_series = Column(Integer, default=0)
    image_dimensions = Column(String(50))  # e.g., "512x512"
    slice_thickness = Column(DECIMAL(10, 2))
    pixel_spacing = Column(String(50))
    
    # File Information
    file_paths = Column(JSONBCompat)  # Array of DICOM file paths
    file_size_bytes = Column(Integer)
    
    # Provider Information
    referring_physician = Column(String(200))
    performing_physician = Column(String(200))
    radiologist = Column(String(200))
    institution_name = Column(String(200))
    department = Column(String(100))
    
    # Status
    status = Column(Enum(StudyStatus), default=StudyStatus.SCHEDULED, nullable=False, index=True)
    
    # AI Analysis Results
    ai_analysis_status = Column(String(50))  # pending, processing, completed, failed
    ai_findings = Column(JSONBCompat)  # Array of AI findings
    ai_confidence_score = Column(DECIMAL(5, 2))
    ai_annotations = Column(JSONBCompat)  # Bounding boxes, segmentations, etc.
    ai_processed_at = Column(DateTime)
    
    # Clinical Findings
    clinical_findings = Column(Text)
    clinical_impression = Column(Text)
    recommendations = Column(Text)
    
    # Quality Control
    image_quality = Column(String(50))  # excellent, good, acceptable, poor
    quality_notes = Column(Text)
    
    # Metadata
    tags = Column(JSONBCompat)  # Array of tags
    notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100))
    updated_by = Column(String(100))
    
    # Archive Status
    is_archived = Column(Boolean, default=False)
    archived_at = Column(DateTime)
    archive_location = Column(String(500))
    
    # Relationships
    # patient = relationship("Patient", back_populates="imaging_studies")
    
    def __repr__(self):
        return f"<ImagingStudy(id={self.id}, uid='{self.study_instance_uid}', modality='{self.modality}')>"
