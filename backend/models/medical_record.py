"""
Medical Record database model
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, DECIMAL, ARRAY
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class RecordType(str, enum.Enum):
    """Medical record type enumeration"""
    DIAGNOSIS = "diagnosis"
    PROCEDURE = "procedure"
    MEDICATION = "medication"
    ALLERGY = "allergy"
    VITAL_SIGNS = "vital_signs"
    LAB_RESULT = "lab_result"
    IMAGING = "imaging"
    NOTE = "note"


class RecordSeverity(str, enum.Enum):
    """Record severity enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RecordStatus(str, enum.Enum):
    """Record status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    RESOLVED = "resolved"
    CHRONIC = "chronic"


class MedicalRecord(Base):
    """
    Medical Record model for patient medical history
    """
    __tablename__ = "medical_records"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey('patients.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Record Type and Basic Info
    record_type = Column(Enum(RecordType), nullable=False, index=True)
    record_date = Column(DateTime, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    
    # Classification
    severity = Column(Enum(RecordSeverity))
    status = Column(Enum(RecordStatus), default=RecordStatus.ACTIVE, index=True)
    
    # Diagnosis Fields
    icd_code = Column(String(20))
    diagnosis_code = Column(String(50))
    
    # Medication Fields
    medication_name = Column(String(200))
    dosage = Column(String(100))
    frequency = Column(String(100))
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    route = Column(String(50))  # oral, IV, topical, etc.
    
    # Procedure Fields
    procedure_code = Column(String(50))
    procedure_name = Column(String(200))
    procedure_date = Column(DateTime)
    procedure_notes = Column(Text)
    
    # Vital Signs Fields (stored as JSONB)
    vital_signs = Column(JSONBCompat)  # {temp, bp_systolic, bp_diastolic, heart_rate, respiratory_rate, oxygen_saturation}
    
    # Lab Results Fields
    lab_test_name = Column(String(200))
    lab_result_value = Column(String(100))
    lab_result_unit = Column(String(50))
    lab_reference_range = Column(String(100))
    lab_status = Column(String(50))  # normal, abnormal, critical
    
    # Provider Information
    provider_name = Column(String(200))
    provider_id = Column(String(100))
    department = Column(String(100))
    facility = Column(String(200))
    
    # Additional Data
    notes = Column(Text)
    attachments = Column(JSONBCompat)  # Array of file references
    tags = Column(ARRAYCompat(String))  # Array of tags for categorization
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100))
    updated_by = Column(String(100))
    
    # Relationships
    # patient = relationship("Patient", back_populates="medical_records")
    
    def __repr__(self):
        return f"<MedicalRecord(id={self.id}, type='{self.record_type}', patient_id={self.patient_id})>"
