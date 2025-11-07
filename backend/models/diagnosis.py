"""
Diagnosis database model for diagnosis workflow
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, DECIMAL, ARRAY
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class DiagnosisStatus(str, enum.Enum):
    """Diagnosis status enumeration"""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    IN_PROGRESS = "in_progress"
    AWAITING_REVIEW = "awaiting_review"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


class DiagnosisPriority(str, enum.Enum):
    """Diagnosis priority enumeration"""
    ROUTINE = "routine"
    URGENT = "urgent"
    EMERGENCY = "emergency"
    STAT = "stat"


class Diagnosis(Base):
    """
    Diagnosis model for managing diagnosis workflow
    """
    __tablename__ = "diagnoses"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Unique Diagnosis Identifier
    diagnosis_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey('patients.id', ondelete='SET NULL'), nullable=False, index=True)
    analysis_job_id = Column(Integer, ForeignKey('analysis_jobs.id', ondelete='SET NULL'), index=True)
    
    # Basic Information
    title = Column(String(200), nullable=False)
    description = Column(Text)
    chief_complaint = Column(Text)
    
    # Status and Priority
    status = Column(Enum(DiagnosisStatus), default=DiagnosisStatus.DRAFT, nullable=False, index=True)
    priority = Column(Enum(DiagnosisPriority), default=DiagnosisPriority.ROUTINE, nullable=False, index=True)
    
    # Clinical Information
    symptoms = Column(JSONBCompat)  # Array of symptoms
    vital_signs = Column(JSONBCompat)  # Current vital signs
    medical_history = Column(Text)
    family_history = Column(Text)
    social_history = Column(Text)
    
    # Diagnostic Codes
    icd_codes = Column(ARRAYCompat(String))  # Array of ICD-10 codes
    primary_diagnosis = Column(String(200))
    secondary_diagnoses = Column(JSONBCompat)  # Array of secondary diagnoses
    
    # Test Results
    lab_results = Column(JSONBCompat)
    imaging_results = Column(JSONBCompat)
    other_test_results = Column(JSONBCompat)
    
    # AI Analysis
    ai_findings = Column(JSONBCompat)  # Array of AI findings
    ai_confidence = Column(DECIMAL(5, 2))
    ai_recommendations = Column(JSONBCompat)  # Array of recommendations
    
    # Clinical Assessment
    clinical_findings = Column(Text)
    differential_diagnoses = Column(JSONBCompat)  # Array of differential diagnoses
    clinical_impression = Column(Text)
    treatment_plan = Column(Text)
    
    # Provider Information
    ordering_physician = Column(String(200))
    reviewing_physician = Column(String(200))
    consulting_physicians = Column(JSONBCompat)  # Array of consulting physicians
    
    # Timeline
    diagnosis_date = Column(DateTime, nullable=False, index=True)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    reviewed_at = Column(DateTime)
    
    # Follow-up
    follow_up_required = Column(String(10))  # Store as string for SQLite compatibility
    follow_up_date = Column(DateTime)
    follow_up_notes = Column(Text)
    
    # Images and Documents
    uploaded_images = Column(JSONBCompat)  # Array of image references
    uploaded_documents = Column(JSONBCompat)  # Array of document references
    
    # Comments and Notes
    comments = Column(JSONBCompat)  # Array of comments
    internal_notes = Column(Text)
    
    # Quality Metrics
    accuracy_score = Column(DECIMAL(5, 2))
    completeness_score = Column(DECIMAL(5, 2))
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100))
    updated_by = Column(String(100))
    
    # Relationships
    # patient = relationship("Patient", back_populates="diagnoses")
    # analysis_job = relationship("AnalysisJob", back_populates="diagnosis")
    
    def __repr__(self):
        return f"<Diagnosis(id={self.id}, diagnosis_id='{self.diagnosis_id}', status='{self.status}')>"
