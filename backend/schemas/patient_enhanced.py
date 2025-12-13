"""
Enhanced Pydantic Schemas for Patient API
Matches SimplePatientsPage.jsx frontend form structure exactly
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date


# ========== NESTED SCHEMAS FOR STRUCTURED DATA ==========

class BasicInformation(BaseModel):
    """Basic patient information"""
    mrn: Optional[str] = Field(None, max_length=50, description="Medical Record Number")
    first_name: str = Field(..., min_length=1, max_length=100, description="First name (required)")
    last_name: Optional[str] = Field(None, max_length=100, description="Last name")
    date_of_birth: Optional[str] = Field(None, description="Date of birth (YYYY-MM-DD)")
    gender: str = Field(..., description="Gender (required)")
    blood_type: Optional[str] = Field(None, description="Blood type")
    profile_photo_url: Optional[str] = Field(None, description="Profile photo URL")
    
    @validator('gender')
    def validate_gender(cls, v):
        allowed = ['male', 'female', 'other', 'prefer_not_to_say', 'Male', 'Female', 'Other', 'Prefer not to say']
        if v not in allowed:
            raise ValueError(f'Gender must be one of {allowed}')
        return v.lower().replace(' ', '_')


class IdentityDocuments(BaseModel):
    """Identity document information"""
    aadhaar_number: Optional[str] = Field(None, max_length=12, description="12-digit Aadhaar number")
    pan_number: Optional[str] = Field(None, max_length=10, description="PAN card number (ABCDE1234F)")
    identity_type: Optional[str] = Field(None, max_length=50)
    identity_number: Optional[str] = Field(None, max_length=100)
    identity_expiry: Optional[str] = Field(None, description="Expiry date (YYYY-MM-DD)")
    
    @validator('aadhaar_number')
    def validate_aadhaar(cls, v):
        if v and len(v) != 12:
            raise ValueError('Aadhaar number must be 12 digits')
        return v
    
    @validator('pan_number')
    def validate_pan(cls, v):
        if v:
            v = v.upper()
            if len(v) != 10:
                raise ValueError('PAN number must be 10 characters')
        return v


class ContactInformation(BaseModel):
    """Contact information"""
    phone: str = Field(..., max_length=20, description="Phone number (required)")
    email: Optional[EmailStr] = Field(None, description="Email address")
    address_line1: Optional[str] = Field(None, description="Address line 1")
    address_line2: Optional[str] = Field(None, description="Address line 2")
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    zip_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field('India', max_length=100)


class EmergencyContact(BaseModel):
    """Emergency contact information"""
    name: Optional[str] = Field(None, max_length=200, description="Full name")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    relationship: Optional[str] = Field(None, max_length=100, description="Relationship to patient")
    email: Optional[EmailStr] = Field(None, description="Email address")


class InsuranceInformation(BaseModel):
    """Insurance information"""
    insurance_provider: Optional[str] = Field(None, max_length=200, description="Insurance provider name")
    policy_number: Optional[str] = Field(None, max_length=100, description="Policy number")
    group_number: Optional[str] = Field(None, max_length=100, description="Group number")
    expiry: Optional[str] = Field(None, description="Expiry date (YYYY-MM-DD)")


class PreviousHospitalInformation(BaseModel):
    """Previous hospital treatment information"""
    previously_treated: bool = Field(False, description="Was patient previously treated elsewhere")
    hospital_name: Optional[str] = Field(None, max_length=200, description="Previous hospital name")
    previous_diagnosis: Optional[str] = Field(None, description="Previous diagnosis")
    treatment_received: Optional[str] = Field(None, description="Treatment received")
    last_visit_date: Optional[str] = Field(None, description="Last visit date (YYYY-MM-DD)")
    medical_records_available: bool = Field(False, description="Medical records available for transfer")
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    previous_mrn: Optional[str] = Field(None, max_length=100, description="Previous hospital MRN")


class ConsentInformation(BaseModel):
    """Consent and authorization information"""
    ai_assist_consent: bool = Field(False, description="Consent for AI-assisted analysis (REQUIRED)")
    data_sharing_consent: bool = Field(False, description="Consent for data sharing")
    research_participation_consent: bool = Field(False, description="Consent for research participation")
    consent_method: Optional[str] = Field('Digital Signature', description="Method of consent")
    consent_signature: Optional[str] = Field(None, max_length=200, description="Digital signature (typed name)")
    consent_timestamp: Optional[str] = Field(None, description="Timestamp of consent")
    
    # Legacy fields
    treatment_consent: bool = Field(False)
    research_consent: bool = Field(False)
    
    @validator('consent_method')
    def validate_consent_method(cls, v):
        allowed = ['Digital Signature', 'Written', 'Verbal', 'digital_signature', 'written', 'verbal']
        if v and v not in allowed:
            raise ValueError(f'Consent method must be one of {allowed}')
        return v


class MedicalInformation(BaseModel):
    """Medical history and current status"""
    allergies: Optional[List[str]] = Field(default=[], description="List of allergies")
    current_medications: Optional[List[Dict[str, Any]]] = Field(default=[], description="Current medications")
    chronic_conditions: Optional[List[Dict[str, Any]]] = Field(default=[], description="Chronic conditions")
    medical_history: Optional[List[str]] = Field(default=[], description="Medical history items")
    height_cm: Optional[int] = Field(None, ge=0, le=300, description="Height in centimeters")
    weight_kg: Optional[float] = Field(None, ge=0, le=500, description="Weight in kilograms")
    bmi: Optional[float] = Field(None, ge=0, le=100, description="Body Mass Index")
    smoking_status: Optional[str] = Field(None, description="Smoking status")
    alcohol_use: Optional[str] = Field(None, description="Alcohol use status")


class ClinicalData(BaseModel):
    """Clinical notes and tags"""
    notes: Optional[str] = Field(None, description="Clinical notes")
    tags: Optional[List[str]] = Field(default=[], description="Tags for categorization")
    priority_level: Optional[str] = Field('normal', description="Priority level")


# ========== MAIN PATIENT SCHEMAS ==========

class PatientBase(BaseModel):
    """Base patient schema with all nested structures"""
    basic_information: BasicInformation
    identity_documents: Optional[IdentityDocuments] = None
    contact_information: ContactInformation
    emergency_contact: Optional[EmergencyContact] = None
    insurance_information: Optional[InsuranceInformation] = None
    previous_hospital_information: Optional[PreviousHospitalInformation] = None
    consent_information: ConsentInformation
    medical_information: Optional[MedicalInformation] = None
    clinical_data: Optional[ClinicalData] = None


class PatientCreate(BaseModel):
    """Schema for creating a new patient"""
    # Flattened structure matching frontend form
    basic_information: BasicInformation
    identity_documents: Optional[IdentityDocuments] = None
    contact_information: ContactInformation
    emergency_contact: Optional[EmergencyContact] = None
    insurance_information: Optional[InsuranceInformation] = None
    previous_hospital_information: Optional[PreviousHospitalInformation] = None
    consent_information: ConsentInformation
    medical_information: Optional[MedicalInformation] = None
    clinical_data: Optional[ClinicalData] = None
    
    @validator('consent_information')
    def validate_ai_consent(cls, v):
        if not v.ai_assist_consent:
            raise ValueError('AI assist consent is required to create a patient')
        return v


class PatientUpdate(BaseModel):
    """Schema for updating a patient (all fields optional)"""
    basic_information: Optional[BasicInformation] = None
    identity_documents: Optional[IdentityDocuments] = None
    contact_information: Optional[ContactInformation] = None
    emergency_contact: Optional[EmergencyContact] = None
    insurance_information: Optional[InsuranceInformation] = None
    previous_hospital_information: Optional[PreviousHospitalInformation] = None
    consent_information: Optional[ConsentInformation] = None
    medical_information: Optional[MedicalInformation] = None
    clinical_data: Optional[ClinicalData] = None
    status: Optional[str] = Field(None, pattern="^(active|inactive|archived|deceased)$")


class PatientResponse(BaseModel):
    """Schema for patient response - comprehensive view"""
    id: int
    mrn: str
    patient_id: str
    
    # Nested data structures
    basic_information: Dict[str, Any]
    identity_documents: Dict[str, Any]
    contact_information: Dict[str, Any]
    emergency_contact: Dict[str, Any]
    insurance_information: Dict[str, Any]
    previous_hospital_information: Dict[str, Any]
    consent_information: Dict[str, Any]
    medical_information: Dict[str, Any]
    clinical_data: Dict[str, Any]
    
    # Metadata
    metadata: Dict[str, Any]
    
    model_config = ConfigDict(from_attributes=True)


class PatientSummary(BaseModel):
    """Simplified patient summary for list views"""
    id: int
    mrn: str
    first_name: str
    last_name: Optional[str]
    full_name: str
    age: Optional[int]
    gender: str
    phone: str
    email: Optional[str]
    profile_photo_url: Optional[str]
    status: str
    last_visit_date: Optional[datetime]
    profile_completeness_score: int
    created_at: datetime
    updated_at: datetime


class PatientListResponse(BaseModel):
    """Schema for paginated patient list response"""
    patients: List[PatientResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class MRNGenerateResponse(BaseModel):
    """Schema for MRN generation response"""
    mrn: str
    message: str


class PhotoUploadResponse(BaseModel):
    """Schema for photo upload response"""
    success: bool
    message: str
    photo_url: Optional[str] = None
    filename: Optional[str] = None
    thumbnail_url: Optional[str] = None


class PhotoDeleteResponse(BaseModel):
    """Schema for photo deletion response"""
    success: bool
    message: str


class PatientSearchQuery(BaseModel):
    """Schema for patient search queries"""
    query: str = Field(..., min_length=1, description="Search query")
    search_fields: Optional[List[str]] = Field(
        default=['mrn', 'name', 'email', 'phone'],
        description="Fields to search in"
    )
    status_filter: Optional[str] = Field(None, description="Filter by status")
    date_from: Optional[date] = Field(None, description="Filter from date")
    date_to: Optional[date] = Field(None, description="Filter to date")


class BulkOperationResponse(BaseModel):
    """Schema for bulk operation responses"""
    success: bool
    message: str
    affected_count: int
    errors: Optional[List[str]] = None


class PatientStatsResponse(BaseModel):
    """Schema for patient statistics"""
    total_patients: int
    active_patients: int
    inactive_patients: int
    archived_patients: int
    new_this_month: int
    avg_profile_completeness: float
    patients_needing_consent_renewal: int
    vip_patients: int


# ========== VALIDATION HELPERS ==========

def validate_date_format(date_str: Optional[str]) -> Optional[date]:
    """Validate and parse date string"""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError('Date must be in YYYY-MM-DD format')


def validate_phone_format(phone: str) -> str:
    """Basic phone validation"""
    # Remove common separators
    cleaned = phone.replace('-', '').replace(' ', '').replace('(', '').replace(')', '')
    if not cleaned.replace('+', '').isdigit():
        raise ValueError('Phone number must contain only digits and separators')
    return phone
