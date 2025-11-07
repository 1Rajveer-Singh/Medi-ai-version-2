"""
Patient management API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, desc
from typing import Optional
from datetime import datetime
import random

from database import get_db
from models.patient import Patient
from schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientResponse,
    PatientListResponse,
    MRNGenerateResponse,
)

router = APIRouter(prefix="/patients", tags=["patients"])


def generate_mrn() -> str:
    """
    Generate a unique Medical Record Number
    Format: MRN-YYYY-XXXXXX### (e.g., MRN-2025-123456789)
    """
    year = datetime.now().year
    random_digits = ''.join([str(random.randint(0, 9)) for _ in range(9)])
    return f"MRN-{year}-{random_digits}"


async def is_mrn_unique(db: AsyncSession, mrn: str) -> bool:
    """Check if MRN is unique in the database"""
    result = await db.execute(select(Patient).where(Patient.patient_id == mrn))
    return result.scalar_one_or_none() is None


@router.post("/generate-mrn", response_model=MRNGenerateResponse, status_code=status.HTTP_200_OK)
async def generate_unique_mrn(db: AsyncSession = Depends(get_db)):
    """
    Generate a unique Medical Record Number (MRN)
    """
    max_attempts = 10
    for _ in range(max_attempts):
        mrn = generate_mrn()
        if await is_mrn_unique(db, mrn):
            return MRNGenerateResponse(
                mrn=mrn,
                message="Unique MRN generated successfully"
            )
    
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Failed to generate unique MRN after multiple attempts"
    )


@router.get("", status_code=status.HTTP_200_OK)
async def get_patients(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    filter: Optional[str] = Query("all", description="Filter by status (all, active, inactive, archived)"),
    search: Optional[str] = Query(None, description="Search by name, email, phone, or MRN"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated list of patients with optional filtering and search
    """
    # Build base query
    query = select(Patient)
    
    # Apply search
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Patient.first_name.ilike(search_term),
                Patient.last_name.ilike(search_term),
                Patient.email.ilike(search_term),
                Patient.phone.ilike(search_term),
                Patient.patient_id.ilike(search_term),
            )
        )
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination and ordering
    query = query.order_by(desc(Patient.created_at))
    query = query.offset((page - 1) * limit).limit(limit)
    
    # Execute query
    result = await db.execute(query)
    patients = result.scalars().all()
    
    # Calculate total pages
    total_pages = (total + limit - 1) // limit if total > 0 else 1
    
    return {
        "patients": [patient.to_dict() for patient in patients],
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages
    }


@router.get("/{patient_id}", response_model=PatientResponse, status_code=status.HTTP_200_OK)
async def get_patient(
    patient_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a single patient by ID
    """
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with ID {patient_id} not found"
        )
    
    return PatientResponse(**patient.to_dict())


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_data: PatientCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new patient record
    """
    # Generate MRN if not provided
    mrn = patient_data.mrn
    if not mrn:
        max_attempts = 10
        for _ in range(max_attempts):
            mrn = generate_mrn()
            if await is_mrn_unique(db, mrn):
                break
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate unique MRN"
            )
    else:
        # Check if provided MRN is unique
        if not await is_mrn_unique(db, mrn):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"MRN {mrn} already exists"
            )
    
    # Parse date of birth
    dob = None
    if patient_data.basic_information.date_of_birth:
        try:
            from datetime import date
            dob_str = patient_data.basic_information.date_of_birth
            if isinstance(dob_str, str):
                dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            else:
                dob = dob_str
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date_of_birth format. Use YYYY-MM-DD"
            )
    
    # Extract gender from basic_information
    gender = None
    if hasattr(patient_data.basic_information, 'gender'):
        gender = patient_data.basic_information.gender
    
    # Build emergency contact JSONB
    emergency_contact = None
    if patient_data.emergency_contact:
        emergency_contact = {
            "full_name": patient_data.emergency_contact.name or "",
            "phone": patient_data.emergency_contact.phone or "",
            "relationship": patient_data.emergency_contact.relationship or "",
            "email": patient_data.emergency_contact.email or ""
        }
    
    # Build insurance JSONB
    insurance = None
    if patient_data.insurance_information:
        insurance = {
            "provider": patient_data.insurance_information.provider or "",
            "policy_number": patient_data.insurance_information.policy_number or "",
            "group_number": getattr(patient_data.insurance_information, 'group_number', ""),
            "expiry": getattr(patient_data.insurance_information, 'expiry', "")
        }
    
    # Build previous hospital JSONB
    previous_hospital = None
    if patient_data.previous_hospital_information:
        previous_hospital = {
            "hospital_name": patient_data.previous_hospital_information.hospital_name or "",
            "city": patient_data.previous_hospital_information.city or "",
            "state": patient_data.previous_hospital_information.state or "",
            "previous_mrn": patient_data.previous_hospital_information.previous_mrn or ""
        }
    
    # Build consent JSONB
    consent = None
    if patient_data.consent_information:
        consent = {
            "treatment_consent": patient_data.consent_information.treatment_consent or False,
            "data_sharing_consent": patient_data.consent_information.data_sharing_consent or False,
            "research_consent": patient_data.consent_information.research_consent or False
        }
    
    # Extract contact info with proper field mapping
    phone = None
    email = None
    address_line1 = None
    city = None
    state = None
    zip_code = None
    country = None
    
    if patient_data.contact_information:
        phone = patient_data.contact_information.phone
        email = patient_data.contact_information.email
        # Handle both 'address' and 'address_line1' field names
        address_line1 = getattr(patient_data.contact_information, 'address_line1', 
                                getattr(patient_data.contact_information, 'address', None))
        city = patient_data.contact_information.city
        state = patient_data.contact_information.state
        zip_code = patient_data.contact_information.zip_code
        country = patient_data.contact_information.country
    
    # Validate required fields
    if not phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number is required"
        )
    
    # Extract identity documents
    aadhaar_number = None
    pan_number = None
    if patient_data.identity_documents:
        id_type = getattr(patient_data.identity_documents, 'identity_type', '').lower()
        id_number = getattr(patient_data.identity_documents, 'identity_number', '')
        
        if id_type == 'aadhaar':
            aadhaar_number = id_number
        elif id_type == 'pan':
            pan_number = id_number
    
    # Create patient record
    patient = Patient(
        patient_id=mrn,
        first_name=patient_data.basic_information.first_name,
        last_name=patient_data.basic_information.last_name,
        date_of_birth=dob,
        gender=gender,
        phone=phone,
        email=email,
        address_line1=address_line1,
        city=city,
        state=state,
        zip_code=zip_code,
        country=country,
        aadhaar_number=aadhaar_number,
        pan_number=pan_number,
        emergency_contact=emergency_contact,
        insurance=insurance,
        previous_hospital=previous_hospital,
        consent=consent
    )
    
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    
    return patient.to_dict()


@router.put("/{patient_id}", response_model=PatientResponse, status_code=status.HTTP_200_OK)
async def update_patient(
    patient_id: int,
    patient_data: PatientUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update an existing patient record
    """
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with ID {patient_id} not found"
        )
    
    # Update basic information
    if patient_data.basic_information:
        if patient_data.basic_information.first_name:
            patient.first_name = patient_data.basic_information.first_name
        if patient_data.basic_information.last_name:
            patient.last_name = patient_data.basic_information.last_name
        if patient_data.basic_information.date_of_birth:
            try:
                patient.date_of_birth = datetime.strptime(
                    patient_data.basic_information.date_of_birth, '%Y-%m-%d'
                )
            except ValueError:
                pass
        if hasattr(patient_data.basic_information, 'gender'):
            patient.gender = patient_data.basic_information.gender
    
    # Update identity documents
    if patient_data.identity_documents:
        id_type = getattr(patient_data.identity_documents, 'identity_type', '').lower()
        id_number = getattr(patient_data.identity_documents, 'identity_number', '')
        
        if id_type == 'aadhaar':
            patient.aadhaar_number = id_number
        elif id_type == 'pan':
            patient.pan_number = id_number
    
    # Update contact information
    if patient_data.contact_information:
        if patient_data.contact_information.email:
            patient.email = patient_data.contact_information.email
        if patient_data.contact_information.phone:
            patient.phone = patient_data.contact_information.phone
        
        # Handle both 'address' and 'address_line1'
        address = getattr(patient_data.contact_information, 'address_line1', 
                         getattr(patient_data.contact_information, 'address', None))
        if address:
            patient.address_line1 = address
        
        if patient_data.contact_information.city:
            patient.city = patient_data.contact_information.city
        if patient_data.contact_information.state:
            patient.state = patient_data.contact_information.state
        if patient_data.contact_information.zip_code:
            patient.zip_code = patient_data.contact_information.zip_code
        if patient_data.contact_information.country:
            patient.country = patient_data.contact_information.country
    
    # Update emergency contact (JSONB)
    if patient_data.emergency_contact:
        patient.emergency_contact = {
            "full_name": patient_data.emergency_contact.name or "",
            "phone": patient_data.emergency_contact.phone or "",
            "relationship": patient_data.emergency_contact.relationship or "",
            "email": patient_data.emergency_contact.email or ""
        }
    
    # Update insurance (JSONB)
    if patient_data.insurance_information:
        patient.insurance = {
            "provider": patient_data.insurance_information.provider or "",
            "policy_number": patient_data.insurance_information.policy_number or "",
            "group_number": getattr(patient_data.insurance_information, 'group_number', ""),
            "expiry": getattr(patient_data.insurance_information, 'expiry', "")
        }
    
    # Update previous hospital (JSONB)
    if patient_data.previous_hospital_information:
        patient.previous_hospital = {
            "hospital_name": patient_data.previous_hospital_information.hospital_name or "",
            "city": patient_data.previous_hospital_information.city or "",
            "state": patient_data.previous_hospital_information.state or "",
            "previous_mrn": patient_data.previous_hospital_information.previous_mrn or ""
        }
    
    # Update consent (JSONB)
    if patient_data.consent_information:
        patient.consent = {
            "treatment_consent": patient_data.consent_information.treatment_consent or False,
            "data_sharing_consent": patient_data.consent_information.data_sharing_consent or False,
            "research_consent": patient_data.consent_information.research_consent or False
        }
    
    await db.commit()
    await db.refresh(patient)
    
    return PatientResponse(**patient.to_dict())


@router.delete("/{patient_id}", status_code=status.HTTP_200_OK)
async def delete_patient(
    patient_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a patient record (soft delete by setting status to 'archived')
    """
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with ID {patient_id} not found"
        )
    
    # Delete the patient
    await db.delete(patient)
    await db.commit()
    
    return {
        "message": f"Patient {patient.patient_id} archived successfully",
        "patient_id": patient_id
    }


@router.get("/search/", response_model=PatientListResponse, status_code=status.HTTP_200_OK)
async def search_patients(
    q: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    Search patients by name, email, phone, or MRN
    """
    search_term = f"%{q}%"
    query = select(Patient).where(
        or_(
            Patient.first_name.ilike(search_term),
            Patient.last_name.ilike(search_term),
            Patient.email.ilike(search_term),
            Patient.phone.ilike(search_term),
            Patient.patient_id.ilike(search_term),
        )
    )
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    query = query.order_by(desc(Patient.created_at))
    query = query.offset((page - 1) * limit).limit(limit)
    
    result = await db.execute(query)
    patients = result.scalars().all()
    
    total_pages = (total + limit - 1) // limit if total > 0 else 1
    
    return PatientListResponse(
        patients=[PatientResponse(**patient.to_dict()) for patient in patients],
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages
    )
