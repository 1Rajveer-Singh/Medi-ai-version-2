"""
Pydantic schemas for Patient API
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


# Nested schemas for structured data
class BasicInformation(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: str = Field(..., description="Date of birth in YYYY-MM-DD format")
    gender: Optional[str] = Field(None, max_length=20)
    profile_photo_url: Optional[str] = None
    blood_type: Optional[str] = Field(None, max_length=10)
    allergies: Optional[str] = None


class IdentityDocuments(BaseModel):
    identity_type: Optional[str] = Field(None, max_length=50)
    identity_number: Optional[str] = Field(None, max_length=100)
    identity_expiry: Optional[str] = Field(None, description="Expiry date in YYYY-MM-DD format")
    aadhaar_number: Optional[str] = Field(None, max_length=12)
    pan_number: Optional[str] = Field(None, max_length=10)


class ContactInformation(BaseModel):
    phone: str = Field(..., min_length=10, max_length=20, description="Phone number (required)")
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    address_line1: Optional[str] = None  # Support both field names
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    zip_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=100)


class EmergencyContact(BaseModel):
    name: Optional[str] = Field(None, max_length=200)
    relationship: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None


class InsuranceInformation(BaseModel):
    provider: Optional[str] = Field(None, max_length=200)
    policy_number: Optional[str] = Field(None, max_length=100)
    group_number: Optional[str] = Field(None, max_length=100)
    expiry: Optional[str] = Field(None, description="Expiry date in YYYY-MM-DD format")


class PreviousHospitalInformation(BaseModel):
    hospital_name: Optional[str] = Field(None, max_length=200)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    previous_mrn: Optional[str] = Field(None, max_length=100)


class ConsentInformation(BaseModel):
    treatment_consent: bool = False
    data_sharing_consent: bool = False
    research_consent: bool = False


# Main Patient schemas
class PatientBase(BaseModel):
    """Base patient schema with all nested structures"""
    basic_information: BasicInformation
    contact_information: ContactInformation  # Make it required since phone is required
    identity_documents: Optional[IdentityDocuments] = None
    emergency_contact: Optional[EmergencyContact] = None
    insurance_information: Optional[InsuranceInformation] = None
    previous_hospital_information: Optional[PreviousHospitalInformation] = None
    consent_information: Optional[ConsentInformation] = None


class PatientCreate(PatientBase):
    """Schema for creating a new patient"""
    mrn: Optional[str] = Field(None, description="Medical Record Number (auto-generated if not provided)")


class PatientUpdate(BaseModel):
    """Schema for updating a patient (all fields optional)"""
    basic_information: Optional[BasicInformation] = None
    identity_documents: Optional[IdentityDocuments] = None
    contact_information: Optional[ContactInformation] = None
    emergency_contact: Optional[EmergencyContact] = None
    insurance_information: Optional[InsuranceInformation] = None
    previous_hospital_information: Optional[PreviousHospitalInformation] = None
    consent_information: Optional[ConsentInformation] = None
    status: Optional[str] = Field(None, pattern="^(active|inactive|archived)$")


class PatientResponse(PatientBase):
    """Schema for patient response"""
    id: int
    patient_id: str  # Changed from mrn
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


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
