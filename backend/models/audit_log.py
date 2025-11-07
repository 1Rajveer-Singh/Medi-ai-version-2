"""
Audit Log database model for tracking system activities
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey
from database_types import JSONBCompat, ARRAYCompat, INETCompat, INET
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class AuditAction(str, enum.Enum):
    """Audit action enumeration"""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    EXPORT = "export"
    IMPORT = "import"
    APPROVE = "approve"
    REJECT = "reject"
    CANCEL = "cancel"


class AuditResource(str, enum.Enum):
    """Audit resource type enumeration"""
    PATIENT = "patient"
    USER = "user"
    MEDICAL_RECORD = "medical_record"
    ANALYSIS_JOB = "analysis_job"
    REPORT = "report"
    IMAGING_STUDY = "imaging_study"
    NOTIFICATION = "notification"
    SYSTEM = "system"


class AuditLog(Base):
    """
    Audit Log model for tracking all system activities
    """
    __tablename__ = "audit_logs"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign Keys
    user_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), index=True)
    
    # Action Details
    action = Column(Enum(AuditAction), nullable=False, index=True)
    resource_type = Column(Enum(AuditResource), nullable=False, index=True)
    resource_id = Column(String(100), index=True)
    resource_name = Column(String(200))
    
    # Description
    description = Column(Text, nullable=False)
    
    # Changes
    old_values = Column(JSONBCompat)  # Previous state
    new_values = Column(JSONBCompat)  # New state
    changed_fields = Column(JSONBCompat)  # Array of changed field names
    
    # Request Details
    ip_address = Column(INETCompat)
    user_agent = Column(Text)
    request_method = Column(String(10))
    request_path = Column(String(500))
    request_id = Column(String(100), index=True)
    
    # Result
    status_code = Column(Integer)
    success = Column(String(10))  # Store as string for SQLite compatibility
    error_message = Column(Text)
    
    # Performance
    duration_ms = Column(Integer)  # Request duration in milliseconds
    
    # Metadata
    tags = Column(JSONBCompat)  # Array of tags for categorization
    extra_data = Column(JSONBCompat)  # Additional context (renamed from 'metadata' to avoid SQLAlchemy conflict)
    
    # Timestamp
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    
    # Relationships
    # user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', resource='{self.resource_type}')>"
