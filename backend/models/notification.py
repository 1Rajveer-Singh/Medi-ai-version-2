"""
Notification database model
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, Boolean
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class NotificationType(str, enum.Enum):
    """Notification type enumeration"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class NotificationCategory(str, enum.Enum):
    """Notification category enumeration"""
    SYSTEM = "system"
    ANALYSIS = "analysis"
    PATIENT = "patient"
    REPORT = "report"
    ALERT = "alert"
    REMINDER = "reminder"
    MESSAGE = "message"


class NotificationChannel(str, enum.Enum):
    """Notification delivery channel enumeration"""
    WEB = "web"
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


class Notification(Base):
    """
    Notification model for system notifications
    """
    __tablename__ = "notifications"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Unique Notification Identifier
    notification_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey('patients.id', ondelete='SET NULL'), index=True)
    analysis_job_id = Column(Integer, ForeignKey('analysis_jobs.id', ondelete='SET NULL'), index=True)
    
    # Notification Details
    type = Column(Enum(NotificationType), nullable=False, index=True)
    category = Column(Enum(NotificationCategory), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    
    # Action and Links
    action_url = Column(String(500))
    action_label = Column(String(100))
    
    # Priority
    priority = Column(Integer, default=0)  # Higher number = higher priority
    is_urgent = Column(Boolean, default=False)
    
    # Read Status
    is_read = Column(Boolean, default=False, index=True)
    read_at = Column(DateTime)
    
    # Delivery Channels
    channels = Column(JSONBCompat)  # Array of delivery channels ["web", "email", "sms"]
    
    # Email Delivery
    email_sent = Column(Boolean, default=False)
    email_sent_at = Column(DateTime)
    email_error = Column(Text)
    
    # SMS Delivery
    sms_sent = Column(Boolean, default=False)
    sms_sent_at = Column(DateTime)
    sms_error = Column(Text)
    
    # Push Notification Delivery
    push_sent = Column(Boolean, default=False)
    push_sent_at = Column(DateTime)
    push_error = Column(Text)
    
    # Additional Data
    extra_data = Column(JSONBCompat)  # Additional context data (renamed from 'metadata' to avoid SQLAlchemy conflict)
    
    # Expiry
    expires_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    # user = relationship("User", back_populates="notifications")
    # patient = relationship("Patient", back_populates="notifications")
    # analysis_job = relationship("AnalysisJob", back_populates="notifications")
    
    def __repr__(self):
        return f"<Notification(id={self.id}, type='{self.type}', user_id={self.user_id})>"
