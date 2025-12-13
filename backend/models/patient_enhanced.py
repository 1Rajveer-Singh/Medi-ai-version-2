"""
Enhanced Patient Database Model - Complete Implementation
Matches all fields from SimplePatientsPage.jsx frontend form
Supports image storage in C:\\Users\\rkste\\Desktop\\Meadi-ai\\img
"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, Enum, Numeric, Date, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import TSVECTOR, JSONB
from database import Base
import enum
from typing import Optional, List, Dict, Any
from datetime import datetime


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
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class ConsentMethod(str, enum.Enum):
    """Consent method enumeration"""
    DIGITAL_SIGNATURE = "digital_signature"
    WRITTEN = "written"
    VERBAL = "verbal"


class BloodType(str, enum.Enum):
    """Blood type enumeration"""
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"
    UNKNOWN = "Unknown"


class Patient(Base):
    """
    Comprehensive Patient Model
    Stores all patient information from the registration form
    """
    __tablename__ = "patients"
    __table_args__ = {'extend_existing': True}

    def __init__(self, **kwargs):
        # Support legacy keyword "mrn" used by seed scripts/tests
        if "mrn" in kwargs and "patient_id" not in kwargs:
            kwargs["patient_id"] = kwargs.pop("mrn")

        # Coerce string inputs into enums for backwards compatibility
        gender_value = kwargs.get("gender")
        if isinstance(gender_value, str):
            normalized = gender_value.lower().replace(" ", "_")
            try:
                kwargs["gender"] = Gender(normalized)
            except ValueError:
                pass

        blood_type_value = kwargs.get("blood_type")
        if isinstance(blood_type_value, str):
            try:
                kwargs["blood_type"] = BloodType(blood_type_value)
            except ValueError:
                kwargs["blood_type"] = BloodType.UNKNOWN

        status_value = kwargs.get("status")
        if isinstance(status_value, str):
            try:
                kwargs["status"] = PatientStatus(status_value)
            except ValueError:
                pass

        consent_method_value = kwargs.get("consent_method")
        if isinstance(consent_method_value, str):
            normalized = consent_method_value.lower().replace(" ", "_")
            try:
                kwargs["consent_method"] = ConsentMethod(normalized)
            except ValueError:
                pass

        super().__init__(**kwargs)

    # ========== PRIMARY KEY ==========
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # ========== MEDICAL RECORD NUMBER (MRN) ==========
    patient_id = Column("mrn", String(50), unique=True, index=True, nullable=False)  # MRN
    
    # ========== BASIC INFORMATION ==========
    first_name = Column(String(100), nullable=False, index=True)
    last_name = Column(String(100), index=True)
    date_of_birth = Column(Date)
    # Use explicit string values for Enum to avoid SQLAlchemy name/value confusion
    gender = Column(Enum("male", "female", "other", "prefer_not_to_say", name="gender_type", create_type=False), nullable=False)
    blood_type = Column(Enum("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "Unknown", name="blood_type_enum", create_type=False), default="Unknown")
    
    # Profile photo
    profile_photo_url = Column(String(500))  # Path: img/patients/MRN-2025-123456789.jpg
    profile_photo_filename = Column(String(255))  # Original filename
    
    # ========== IDENTITY DOCUMENTS ==========
    aadhaar_number = Column(String(12))  # 12-digit Aadhaar
    pan_number = Column(String(10))  # PAN format: ABCDE1234F
    
    # Generic identity fields
    identity_type = Column(String(50))
    identity_number = Column(String(100))
    identity_expiry = Column(DateTime)
    
    # ========== CONTACT INFORMATION ==========
    phone = Column(String(20), nullable=False, index=True)  # Required
    email = Column(String(255), index=True)
    address_line1 = Column(Text)
    address_line2 = Column(Text)
    city = Column(String(100), index=True)
    state = Column(String(100), index=True)
    zip_code = Column(String(20))
    country = Column(String(100), default='India')
    
    # Full address (for backward compatibility)
    address = Column(Text)
    
    # ========== EMERGENCY CONTACT ==========
    emergency_contact_name = Column(String(200))
    emergency_contact_relationship = Column(String(100))
    emergency_contact_phone = Column(String(20))
    emergency_contact_email = Column(String(255))
    
    # ========== INSURANCE INFORMATION ==========
    insurance_provider = Column(String(200))
    insurance_policy_number = Column(String(100))
    insurance_group_number = Column(String(100))
    insurance_expiry = Column(DateTime)
    
    # ========== PREVIOUS HOSPITAL INFORMATION ==========
    previously_treated = Column(Boolean, default=False)
    previous_hospital_name = Column(String(200))
    previous_hospital_city = Column(String(100))
    previous_hospital_state = Column(String(100))
    previous_hospital_mrn = Column(String(100))
    previous_diagnosis = Column(Text)
    previous_treatment_received = Column(Text)
    previous_last_visit_date = Column(Date)
    previous_medical_records_available = Column(Boolean, default=False)
    
    # ========== CONSENT INFORMATION ==========
    ai_assist_consent = Column(Boolean, default=False, nullable=False)  # Required
    data_sharing_consent = Column(Boolean, default=False)
    research_participation_consent = Column(Boolean, default=False)
    
    consent_method = Column(Enum("digital_signature", "written", "verbal", name="consent_method_type", create_type=False), default="digital_signature")
    consent_signature = Column(String(200))  # Typed name for digital signature
    consent_timestamp = Column(DateTime, server_default=func.now())
    
    # Legacy consent fields (for backward compatibility)
    treatment_consent = Column(Boolean, default=False)
    research_consent = Column(Boolean, default=False)
    
    # ========== MEDICAL INFORMATION ==========
    allergies = Column(ARRAY(Text))  # Array of allergy strings
    current_medications = Column(JSONB)  # JSON array of medications
    chronic_conditions = Column(JSONB)  # JSON array of conditions
    medical_history = Column(ARRAY(Text))  # Array of medical history items
    
    # Vital statistics
    height_cm = Column(Integer)
    weight_kg = Column(Numeric(5, 2))
    bmi = Column(Numeric(5, 2))
    
    # Lifestyle
    smoking_status = Column(String(50))  # 'never', 'former', 'current'
    alcohol_use = Column(String(50))  # 'none', 'occasional', 'moderate', 'heavy'
    
    # ========== CLINICAL NOTES & TAGS ==========
    notes = Column(Text)
    tags = Column(ARRAY(String))  # Array of tags
    priority_level = Column(String(20), default='normal')  # 'low', 'normal', 'high', 'critical'
    
    # ========== STATUS & METADATA ==========
    status = Column(Enum("active", "inactive", "archived", "deceased", name="patient_status", create_type=False), default="active", nullable=False, index=True)
    
    # Audit trail
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100))
    updated_by = Column(String(100))
    
    # Last activity tracking
    last_visit_date = Column(DateTime, index=True)
    last_appointment_date = Column(DateTime)
    next_appointment_date = Column(DateTime)
    
    # ========== ADDITIONAL METADATA ==========
    registration_date = Column(DateTime, server_default=func.now())
    is_vip = Column(Boolean, default=False)
    preferred_language = Column(String(50), default='English')
    communication_preferences = Column(JSONB)  # Email, SMS, Phone preferences
    
    # Data quality
    profile_completeness_score = Column(Integer, default=0)  # 0-100 auto-calculated
    data_verification_status = Column(String(50), default='pending')  # 'pending', 'verified', 'incomplete'
    
    # Soft delete
    deleted_at = Column(DateTime)
    is_deleted = Column(Boolean, default=False, index=True)
    
    # Full-text search
    search_vector = Column(TSVECTOR)

    def __repr__(self):
        return f"<Patient(id={self.id}, mrn='{self.patient_id}', name='{self.first_name} {self.last_name}')>"
    
    @property
    def mrn(self) -> Optional[str]:
        """Backwards-compatible alias for medical record number."""
        return self.patient_id

    @mrn.setter
    def mrn(self, value: Optional[str]) -> None:
        self.patient_id = value

    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """
        Convert patient model to dictionary
        
        Args:
            include_sensitive: Whether to include sensitive fields (identity docs)
        
        Returns:
            Dictionary representation of patient
        """
        data = {
            "id": self.id,
            "mrn": self.patient_id,
            "patient_id": self.patient_id,
            
            # Basic information
            "basic_information": {
                "first_name": self.first_name,
                "last_name": self.last_name,
                "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
                "gender": self.gender if self.gender else None,
                "blood_type": self.blood_type if self.blood_type else None,
                "profile_photo_url": self.profile_photo_url,
                "profile_photo_filename": self.profile_photo_filename,
            },

            # Identity documents (non-sensitive fields only by default)
            "identity_documents": {
                "identity_type": self.identity_type if include_sensitive else None,
                "identity_number": self.identity_number if include_sensitive else None,
                "identity_expiry": self.identity_expiry.isoformat() if (self.identity_expiry and include_sensitive) else None,
                "aadhaar_number": self.aadhaar_number if include_sensitive else None,
                "pan_number": self.pan_number if include_sensitive else None,
            } if include_sensitive else {},
            
            # Contact information
            "contact_information": {
                "phone": self.phone,
                "email": self.email,
                "address_line1": self.address_line1,
                "address_line2": self.address_line2,
                "city": self.city,
                "state": self.state,
                "zip_code": self.zip_code,
                "country": self.country,
                "address": self.address,
            },
            
            # Emergency contact
            "emergency_contact": {
                "name": self.emergency_contact_name,
                "relationship": self.emergency_contact_relationship,
                "phone": self.emergency_contact_phone,
                "email": self.emergency_contact_email,
            },
            
            # Insurance information
            "insurance_information": {
                "provider": self.insurance_provider,
                "policy_number": self.insurance_policy_number,
                "group_number": self.insurance_group_number,
                "expiry": self.insurance_expiry.isoformat() if self.insurance_expiry else None,
            },
            
            # Previous hospital information
            "previous_hospital_information": {
                "previously_treated": self.previously_treated,
                "hospital_name": self.previous_hospital_name,
                "city": self.previous_hospital_city,
                "state": self.previous_hospital_state,
                "previous_mrn": self.previous_hospital_mrn,
                "previous_diagnosis": self.previous_diagnosis,
                "treatment_received": self.previous_treatment_received,
                "last_visit_date": self.previous_last_visit_date.isoformat() if self.previous_last_visit_date else None,
                "medical_records_available": self.previous_medical_records_available,
            },
            
            # Consent information
            "consent_information": {
                "ai_assist_consent": self.ai_assist_consent,
                "data_sharing_consent": self.data_sharing_consent,
                "research_participation_consent": self.research_participation_consent,
                "consent_method": self.consent_method if self.consent_method else None,
                "consent_signature": self.consent_signature,
                "consent_timestamp": self.consent_timestamp.isoformat() if self.consent_timestamp else None,
                "treatment_consent": self.treatment_consent,
                "research_consent": self.research_consent,
            },
            
            # Medical information
            "medical_information": {
                "allergies": self.allergies or [],
                "current_medications": self.current_medications or [],
                "chronic_conditions": self.chronic_conditions or [],
                "medical_history": self.medical_history or [],
                "height_cm": self.height_cm,
                "weight_kg": float(self.weight_kg) if self.weight_kg else None,
                "bmi": float(self.bmi) if self.bmi else None,
                "smoking_status": self.smoking_status,
                "alcohol_use": self.alcohol_use,
            },
            
            # Clinical data
            "clinical_data": {
                "notes": self.notes,
                "tags": self.tags or [],
                "priority_level": self.priority_level,
            },
            
            # Metadata
            "metadata": {
                "status": self.status if self.status else None,
                "created_at": self.created_at.isoformat() if self.created_at else None,
                "updated_at": self.updated_at.isoformat() if self.updated_at else None,
                "created_by": self.created_by,
                "updated_by": self.updated_by,
                "last_visit_date": self.last_visit_date.isoformat() if self.last_visit_date else None,
                "last_appointment_date": self.last_appointment_date.isoformat() if self.last_appointment_date else None,
                "next_appointment_date": self.next_appointment_date.isoformat() if self.next_appointment_date else None,
                "registration_date": self.registration_date.isoformat() if self.registration_date else None,
                "is_vip": self.is_vip,
                "preferred_language": self.preferred_language,
                "profile_completeness_score": self.profile_completeness_score,
                "data_verification_status": self.data_verification_status,
            }
        }
        
        # Include sensitive identity documents only if requested
        if include_sensitive:
            data["identity_documents"] = {
                "aadhaar_number": self.aadhaar_number,
                "pan_number": self.pan_number,
                "identity_type": self.identity_type,
                "identity_number": self.identity_number,
                "identity_expiry": self.identity_expiry.isoformat() if self.identity_expiry else None,
            }
        
        return data
    
    def get_full_name(self) -> str:
        """Get patient's full name"""
        if self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name
    
    def get_age(self) -> Optional[int]:
        """Calculate patient's age from date of birth"""
        if not self.date_of_birth:
            return None
        
        from datetime import date
        today = date.today()
        age = today.year - self.date_of_birth.year
        
        # Adjust if birthday hasn't occurred this year
        if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        
        return age
    
    def get_profile_photo_path(self) -> str:
        """Get full path to profile photo for file system access"""
        if self.profile_photo_url:
            import os
            from pathlib import Path
            # Use relative path from project root or environment variable
            project_root = Path(__file__).parent.parent.parent
            base_path = os.getenv("PROJECT_ROOT", str(project_root))
            return os.path.join(base_path, self.profile_photo_url.replace('/', os.sep))
        return None
    
    def has_complete_profile(self) -> bool:
        """Check if patient profile is complete (>= 80% completeness)"""
        return self.profile_completeness_score >= 80
    
    def requires_consent_renewal(self) -> bool:
        """Check if consent needs renewal (older than 1 year)"""
        if not self.consent_timestamp:
            return True
        
        from datetime import datetime, timedelta
        one_year_ago = datetime.now() - timedelta(days=365)
        return self.consent_timestamp < one_year_ago
