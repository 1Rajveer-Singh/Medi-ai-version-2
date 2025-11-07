"""
Patient database model
"""
from sqlalchemy import Column, String, Integer, DateTime, Date, Boolean, Text, Enum
from sqlalchemy.sql import func
from database import Base
from database_types import JSONBCompat, ARRAYCompat
import enum


class PatientStatus(str, enum.Enum):
    """Patient status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"
    DECEASED = "deceased"


class Gender(str, enum.Enum):
    """Gender enumeration"""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNKNOWN = "unknown"


class Patient(Base):
    """
    Patient model representing patient records in the database
    Simplified structure matching the new patient table schema
    """
    __tablename__ = "patients"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Medical Record Number (unique identifier)
    patient_id = Column(String(50), unique=True, index=True, nullable=False)  # MRN
    
    # Basic Information
    first_name = Column(String(100), nullable=False, index=True)
    last_name = Column(String(100))
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(20))
    profile_photo_url = Column(Text)
    
    # Identity Documents
    aadhaar_number = Column(String(12))
    pan_number = Column(String(10))
    
    # Contact Information
    phone = Column(String(15), nullable=False)
    email = Column(String(255))
    address_line1 = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    zip_code = Column(String(20))
    country = Column(String(100))
    
    # JSONB columns for nested data structures
    emergency_contact = Column(JSONBCompat)  # { full_name, phone, relationship }
    insurance = Column(JSONBCompat)  # { provider, policy_number }
    previous_hospital = Column(JSONBCompat)  # nested structure with flags + URLs
    consent = Column(JSONBCompat)  # hardcore legal stuff here
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Patient(id={self.id}, patient_id='{self.patient_id}', name='{self.first_name} {self.last_name}')>"
    
    def to_dict(self):
        """Convert model to dictionary with nested structure for frontend"""
        # Basic information
        basic_information = {
            "mrn": self.patient_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "gender": self.gender,
            "profile_photo_url": self.profile_photo_url,
        }
        
        # Identity documents
        identity_documents = {
            "aadhaar_number": self.aadhaar_number,
            "pan_number": self.pan_number,
        }
        
        # Contact information
        contact_information = {
            "phone": self.phone,
            "email": self.email,
            "address_line1": self.address_line1,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "country": self.country,
        }
        
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "basic_information": basic_information,
            "identity_documents": identity_documents,
            "contact_information": contact_information,
            "emergency_contact": self.emergency_contact or {},
            "insurance_information": self.insurance or {},
            "previous_hospital_information": self.previous_hospital or {},
            "consent_information": self.consent or {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            # Legacy flat fields for backward compatibility
            "first_name": self.first_name,
            "last_name": self.last_name,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "gender": self.gender,
            "phone": self.phone,
            "email": self.email,
        }
