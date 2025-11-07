"""
Analysis Job database model for AI analysis tracking
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, DECIMAL, ARRAY
from database_types import JSONBCompat, ARRAYCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class AnalysisType(str, enum.Enum):
    """Analysis type enumeration"""
    IMAGING = "imaging"
    CLINICAL = "clinical"
    DRUG = "drug"
    COMPREHENSIVE = "comprehensive"
    PRECISION_MEDICINE = "precision_medicine"
    RESEARCH = "research"
    CUSTOM = "custom"


class AnalysisStatus(str, enum.Enum):
    """Analysis status enumeration"""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AnalysisPriority(str, enum.Enum):
    """Analysis priority enumeration"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class AnalysisJob(Base):
    """
    Analysis Job model for tracking AI analysis tasks
    """
    __tablename__ = "analysis_jobs"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Unique Job Identifier
    job_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey('patients.id', ondelete='SET NULL'), index=True)
    
    # Job Configuration
    analysis_type = Column(Enum(AnalysisType), nullable=False, index=True)
    priority = Column(Enum(AnalysisPriority), default=AnalysisPriority.NORMAL, index=True)
    requested_agents = Column(ARRAYCompat(String))  # Array of agent names
    
    # Input Data
    input_data = Column(JSONBCompat, nullable=False)
    file_paths = Column(ARRAYCompat(String))  # Array of file paths
    dicom_study_id = Column(String(100))
    
    # Job Status
    status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING, nullable=False, index=True)
    progress = Column(Integer, default=0)  # 0-100
    current_step = Column(String(100))
    
    # Results
    results = Column(JSONBCompat)
    confidence_score = Column(DECIMAL(5, 2))  # 0.00 - 100.00
    findings_count = Column(Integer, default=0)
    recommendations_count = Column(Integer, default=0)
    
    # Agent-Specific Results
    imaging_agent_result = Column(JSONBCompat)
    clinical_agent_result = Column(JSONBCompat)
    drug_agent_result = Column(JSONBCompat)
    history_agent_result = Column(JSONBCompat)
    precision_medicine_result = Column(JSONBCompat)
    research_agent_result = Column(JSONBCompat)
    
    # Execution Details
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    error_message = Column(Text)
    error_traceback = Column(Text)
    retry_count = Column(Integer, default=0)
    
    # Performance Metrics
    queue_time_seconds = Column(Integer)
    processing_time_seconds = Column(Integer)
    total_time_seconds = Column(Integer)
    
    # Celery Task Info
    celery_task_id = Column(String(100), unique=True, index=True)
    celery_worker_name = Column(String(200))
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    created_by = Column(String(100))
    cancelled_by = Column(String(100))
    cancelled_at = Column(DateTime)
    cancellation_reason = Column(Text)
    
    # Relationships
    # patient = relationship("Patient", back_populates="analysis_jobs")
    
    def __repr__(self):
        return f"<AnalysisJob(id={self.id}, job_id='{self.job_id}', status='{self.status}')>"
