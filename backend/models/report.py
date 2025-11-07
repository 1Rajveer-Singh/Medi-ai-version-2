"""
Report database model for PDF report management
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, BigInteger, Boolean
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class ReportType(str, enum.Enum):
    """Report type enumeration"""
    DIAGNOSIS = "diagnosis"
    IMAGING = "imaging"
    LAB = "lab"
    COMPREHENSIVE = "comprehensive"
    DISCHARGE = "discharge"
    PROGRESS = "progress"
    CONSULTATION = "consultation"
    CUSTOM = "custom"


class ReportStatus(str, enum.Enum):
    """Report status enumeration"""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Report(Base):
    """
    Report model for managing PDF reports
    """
    __tablename__ = "reports"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Unique Report Identifier
    report_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey('patients.id', ondelete='SET NULL'), index=True)
    analysis_job_id = Column(Integer, ForeignKey('analysis_jobs.id', ondelete='SET NULL'), index=True)
    
    # Report Metadata
    report_type = Column(Enum(ReportType), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(Enum(ReportStatus), default=ReportStatus.DRAFT, nullable=False, index=True)
    
    # File Information
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(BigInteger)
    mime_type = Column(String(100))
    
    # Content
    summary = Column(Text)
    content = Column(Text)  # Extracted text content for search
    sections = Column(JSONBCompat)  # {section_name: content}
    findings = Column(JSONBCompat)  # Array of findings
    recommendations = Column(JSONBCompat)  # Array of recommendations
    
    # Metadata
    version = Column(Integer, default=1)
    previous_version_id = Column(Integer, ForeignKey('reports.id', ondelete='SET NULL'))
    
    # Provider Information
    generated_by = Column(String(200))
    reviewed_by = Column(String(200))
    approved_by = Column(String(200))
    
    # Dates
    report_date = Column(DateTime, nullable=False, index=True)
    reviewed_at = Column(DateTime)
    approved_at = Column(DateTime)
    published_at = Column(DateTime)
    
    # Access Control
    is_public = Column(Boolean, default=False)
    access_level = Column(String(50))  # public, internal, restricted, confidential
    allowed_roles = Column(JSONBCompat)  # Array of roles
    
    # Search
    tags = Column(JSONBCompat)  # Array of tags
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100))
    updated_by = Column(String(100))
    
    # Download Tracking
    download_count = Column(Integer, default=0)
    last_downloaded_at = Column(DateTime)
    last_downloaded_by = Column(String(100))
    
    # Relationships
    # patient = relationship("Patient", back_populates="reports")
    # analysis_job = relationship("AnalysisJob", back_populates="reports")
    
    def __repr__(self):
        return f"<Report(id={self.id}, report_id='{self.report_id}', type='{self.report_type}')>"
