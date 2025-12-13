"""Enhanced Patient Management API Endpoints."""

from datetime import datetime, date, time
import json
import random
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.patient_enhanced import (
    Patient,
    PatientStatus,
    ConsentMethod,
    Gender,
    BloodType,
)
from schemas.patient_enhanced import (
    MRNGenerateResponse,
    PatientCreate,
    PatientListResponse,
    PatientResponse,
    PatientStatsResponse,
    PatientUpdate,
    PhotoDeleteResponse,
    PhotoUploadResponse,
)
from utils.image_storage import (
    delete_patient_photo,
    get_image_info,
    get_patient_photo_path,
    save_patient_photo,
    cleanup_old_photos,
)


router = APIRouter(prefix="/patients", tags=["patients"])


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def generate_mrn() -> str:
    """Generate a Medical Record Number with year prefix."""
    year = datetime.now().year
    random_digits = "".join(str(random.randint(0, 9)) for _ in range(9))
    return f"MRN-{year}-{random_digits}"


async def is_mrn_unique(db: AsyncSession, mrn: str) -> bool:
    """Check MRN uniqueness in the database."""
    result = await db.execute(select(Patient).where(Patient.patient_id == mrn))
    return result.scalar_one_or_none() is None


def parse_date(value: Optional[str]) -> Optional[date]:
    """Parse YYYY-MM-DD strings into date objects."""
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_datetime(value: Optional[str]) -> Optional[datetime]:
    """Parse ISO datetime strings, tolerating date-only values."""
    if not value:
        return None
    try:
        dt = None
        if len(value) == 10:
            parsed_date = datetime.strptime(value, "%Y-%m-%d").date()
            dt = datetime.combine(parsed_date, time.min)
        else:
            dt = datetime.fromisoformat(value)
        
        # Ensure naive datetime for PostgreSQL TIMESTAMP WITHOUT TIME ZONE
        if dt and dt.tzinfo is not None:
            # Convert to UTC first if it has timezone info, then strip it
            dt = dt.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        return dt
    except ValueError:
        return None


def normalize_enum_value(raw_value: Optional[str]) -> Optional[str]:
    """Normalize user-provided enum strings."""
    if raw_value is None:
        return None
    return raw_value.lower().replace(" ", "_")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post("/generate-mrn", response_model=MRNGenerateResponse, status_code=status.HTTP_200_OK)
async def generate_unique_mrn(db: AsyncSession = Depends(get_db)) -> MRNGenerateResponse:
    """Return a unique MRN, retrying collisions a few times."""
    for _ in range(10):
        candidate = generate_mrn()
        if await is_mrn_unique(db, candidate):
            return MRNGenerateResponse(mrn=candidate, message="Unique MRN generated successfully")
    raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Failed to generate unique MRN after multiple attempts")


@router.get("", response_model=PatientListResponse, status_code=status.HTTP_200_OK)
async def get_patients(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    filter: Optional[str] = Query("all", description="Filter by status"),
    search: Optional[str] = Query(None, description="Search term"),
    db: AsyncSession = Depends(get_db),
) -> PatientListResponse:
    """Return a paginated list of patients."""
    try:
        base_query = select(Patient).where(Patient.is_deleted.is_(False))

        if filter and filter != "all":
            try:
                status_filter = filter
            except ValueError:
                raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid status filter: {filter}")
            base_query = base_query.where(Patient.status == status_filter)

        if search:
            search_term = f"%{search}%"
            base_query = base_query.where(
                or_(
                    Patient.first_name.ilike(search_term),
                    Patient.last_name.ilike(search_term),
                    Patient.email.ilike(search_term),
                    Patient.phone.ilike(search_term),
                    Patient.patient_id.ilike(search_term),
                    Patient.aadhaar_number.ilike(search_term),
                    Patient.pan_number.ilike(search_term),
                )
            )

        count_query = select(func.count()).select_from(base_query.subquery())
        total = (await db.execute(count_query)).scalar() or 0

        records_query = (
            base_query.order_by(desc(Patient.created_at))
            .offset((page - 1) * limit)
            .limit(limit)
        )

        result = await db.execute(records_query)
        patients = result.scalars().all()

        patient_responses = [PatientResponse(**patient.to_dict(include_sensitive=False)) for patient in patients]
        total_pages = (total + limit - 1) // limit if total else 0

        return PatientListResponse(
            patients=patient_responses,
            total=total,
            page=page,
            limit=limit,
            total_pages=total_pages,
        )
    except Exception as e:
        print(f"Error fetching patients: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Internal Server Error: {str(e)}")


@router.get("/{patient_id}", response_model=PatientResponse, status_code=status.HTTP_200_OK)
async def get_patient(
    patient_id: int,
    include_sensitive: bool = Query(False, description="Include sensitive data"),
    db: AsyncSession = Depends(get_db),
) -> PatientResponse:
    """Fetch a patient by primary key."""

    result = await db.execute(
        select(Patient).where(and_(Patient.id == patient_id, Patient.is_deleted.is_(False)))
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Patient with ID {patient_id} not found")

    return PatientResponse(**patient.to_dict(include_sensitive=include_sensitive))


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_data: str = Form(..., description="JSON patient data"),
    photo: Optional[UploadFile] = File(None, description="Patient profile photo"),
    db: AsyncSession = Depends(get_db),
) -> PatientResponse:
    """Create a patient record, optionally saving a profile photo."""

    try:
        payload = json.loads(patient_data)
        patient_input = PatientCreate(**payload)
    except json.JSONDecodeError as exc:
        print(f"JSON decode error: {exc}")
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid JSON data: {exc}")
    except ValueError as exc:
        # Pydantic validation errors come as ValueError
        print(f"Validation error: {exc}")
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Validation error: {exc}")
    except Exception as exc:
        print(f"Unexpected error parsing patient data: {exc}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid patient data: {exc}")

    mrn = patient_input.basic_information.mrn
    if mrn:
        if not await is_mrn_unique(db, mrn):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"MRN '{mrn}' already exists")
    else:
        for _ in range(10):
            candidate = generate_mrn()
            if await is_mrn_unique(db, candidate):
                mrn = candidate
                break
        if not mrn:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Failed to generate unique MRN")

    photo_url = None
    if photo:
        relative_url, _, error = save_patient_photo(photo, mrn, create_thumbnail=True)
        if error:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, error)
        photo_url = relative_url
        cleanup_old_photos(mrn, keep_latest=2)

    consent_method_value = normalize_enum_value(patient_input.consent_information.consent_method)

    patient = Patient(
        mrn=mrn,
        first_name=patient_input.basic_information.first_name,
        last_name=patient_input.basic_information.last_name,
        date_of_birth=parse_date(patient_input.basic_information.date_of_birth),
        gender=normalize_enum_value(patient_input.basic_information.gender),
        blood_type=patient_input.basic_information.blood_type,
        profile_photo_url=photo_url or patient_input.basic_information.profile_photo_url,
        aadhaar_number=patient_input.identity_documents.aadhaar_number if patient_input.identity_documents else None,
        pan_number=patient_input.identity_documents.pan_number if patient_input.identity_documents else None,
        identity_type=patient_input.identity_documents.identity_type if patient_input.identity_documents else None,
        identity_number=patient_input.identity_documents.identity_number if patient_input.identity_documents else None,
        identity_expiry=parse_datetime(patient_input.identity_documents.identity_expiry) if patient_input.identity_documents else None,
        phone=patient_input.contact_information.phone,
        email=patient_input.contact_information.email,
        address_line1=patient_input.contact_information.address_line1,
        address_line2=patient_input.contact_information.address_line2,
        city=patient_input.contact_information.city,
        state=patient_input.contact_information.state,
        zip_code=patient_input.contact_information.zip_code,
        country=patient_input.contact_information.country,
        emergency_contact_name=patient_input.emergency_contact.name if patient_input.emergency_contact else None,
        emergency_contact_phone=patient_input.emergency_contact.phone if patient_input.emergency_contact else None,
        emergency_contact_relationship=patient_input.emergency_contact.relationship if patient_input.emergency_contact else None,
        emergency_contact_email=patient_input.emergency_contact.email if patient_input.emergency_contact else None,
        insurance_provider=patient_input.insurance_information.insurance_provider if patient_input.insurance_information else None,
        insurance_policy_number=patient_input.insurance_information.policy_number if patient_input.insurance_information else None,
        insurance_group_number=patient_input.insurance_information.group_number if patient_input.insurance_information else None,
        insurance_expiry=parse_datetime(patient_input.insurance_information.expiry) if patient_input.insurance_information else None,
        previously_treated=patient_input.previous_hospital_information.previously_treated if patient_input.previous_hospital_information else False,
        previous_hospital_name=patient_input.previous_hospital_information.hospital_name if patient_input.previous_hospital_information else None,
        previous_hospital_city=patient_input.previous_hospital_information.city if patient_input.previous_hospital_information else None,
        previous_hospital_state=patient_input.previous_hospital_information.state if patient_input.previous_hospital_information else None,
        previous_hospital_mrn=patient_input.previous_hospital_information.previous_mrn if patient_input.previous_hospital_information else None,
        previous_diagnosis=patient_input.previous_hospital_information.previous_diagnosis if patient_input.previous_hospital_information else None,
        previous_treatment_received=patient_input.previous_hospital_information.treatment_received if patient_input.previous_hospital_information else None,
        previous_last_visit_date=parse_date(patient_input.previous_hospital_information.last_visit_date) if patient_input.previous_hospital_information else None,
        previous_medical_records_available=patient_input.previous_hospital_information.medical_records_available if patient_input.previous_hospital_information else False,
        ai_assist_consent=patient_input.consent_information.ai_assist_consent,
        data_sharing_consent=patient_input.consent_information.data_sharing_consent,
        research_participation_consent=patient_input.consent_information.research_participation_consent,
        consent_method=consent_method_value,
        consent_signature=patient_input.consent_information.consent_signature,
        consent_timestamp=parse_datetime(patient_input.consent_information.consent_timestamp) or datetime.now(),
        treatment_consent=patient_input.consent_information.treatment_consent,
        research_consent=patient_input.consent_information.research_consent,
        allergies=patient_input.medical_information.allergies if patient_input.medical_information else None,
        current_medications=patient_input.medical_information.current_medications if patient_input.medical_information else None,
        chronic_conditions=patient_input.medical_information.chronic_conditions if patient_input.medical_information else None,
        medical_history=patient_input.medical_information.medical_history if patient_input.medical_information else None,
        height_cm=patient_input.medical_information.height_cm if patient_input.medical_information else None,
        weight_kg=patient_input.medical_information.weight_kg if patient_input.medical_information else None,
        bmi=patient_input.medical_information.bmi if patient_input.medical_information else None,
        smoking_status=patient_input.medical_information.smoking_status if patient_input.medical_information else None,
        alcohol_use=patient_input.medical_information.alcohol_use if patient_input.medical_information else None,
        notes=patient_input.clinical_data.notes if patient_input.clinical_data else None,
        tags=patient_input.clinical_data.tags if patient_input.clinical_data else None,
        priority_level=patient_input.clinical_data.priority_level if patient_input.clinical_data else "normal",
        status="active",
        created_by="system",
    )

    try:
        db.add(patient)
        await db.commit()
        await db.refresh(patient)
    except Exception as db_error:
        print(f"Database error during patient creation: {db_error}")
        import traceback
        traceback.print_exc()
        await db.rollback()
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Database error: {str(db_error)}")

    return PatientResponse(**patient.to_dict(include_sensitive=False))


@router.put("/{patient_id}", response_model=PatientResponse, status_code=status.HTTP_200_OK)
async def update_patient(
    patient_id: int,
    patient_data: str = Form(..., description="JSON patient data"),
    photo: Optional[UploadFile] = File(None, description="Patient profile photo"),
    db: AsyncSession = Depends(get_db),
) -> PatientResponse:
    """Update an existing patient record."""

    try:
        payload = json.loads(patient_data)
        patient_input = PatientUpdate(**payload)
    except json.JSONDecodeError as exc:
        print(f"JSON decode error: {exc}")
        print(f"Received data: {patient_data[:200]}")
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid JSON data: {exc}")
    except Exception as exc:
        print(f"Validation error: {exc}")
        print(f"Payload: {patient_data[:200]}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid patient data: {exc}")

    result = await db.execute(
        select(Patient).where(and_(Patient.id == patient_id, Patient.is_deleted.is_(False)))
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Patient with ID {patient_id} not found")

    if photo:
        if patient.profile_photo_url:
            delete_patient_photo(patient.profile_photo_url)
        relative_url, _, error = save_patient_photo(photo, patient.patient_id, create_thumbnail=True)
        if error:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, error)
        patient.profile_photo_url = relative_url
        patient.profile_photo_filename = photo.filename
        cleanup_old_photos(patient.patient_id, keep_latest=2)

    update_payload = patient_input.model_dump(exclude_unset=True)

    if basic := update_payload.get("basic_information"):
        if "first_name" in basic:
            patient.first_name = basic["first_name"]
        if "last_name" in basic:
            patient.last_name = basic["last_name"]
        if "date_of_birth" in basic:
            patient.date_of_birth = parse_date(basic["date_of_birth"])
        if "gender" in basic:
            normalized = normalize_enum_value(basic["gender"])
            try:
                patient.gender = normalized if normalized else None
            except ValueError:
                raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid gender: {basic['gender']}")
        if "blood_type" in basic and basic["blood_type"]:
            try:
                patient.blood_type = basic["blood_type"]
            except ValueError:
                patient.blood_type = "Unknown"
        if "profile_photo_url" in basic and not photo:
            patient.profile_photo_url = basic["profile_photo_url"]

    if identity := update_payload.get("identity_documents"):
        if "aadhaar_number" in identity:
            patient.aadhaar_number = identity["aadhaar_number"]
        if "pan_number" in identity:
            patient.pan_number = identity["pan_number"]
        if "identity_type" in identity:
            patient.identity_type = identity["identity_type"]
        if "identity_number" in identity:
            patient.identity_number = identity["identity_number"]
        if "identity_expiry" in identity:
            patient.identity_expiry = parse_datetime(identity["identity_expiry"])

    if contact := update_payload.get("contact_information"):
        if "phone" in contact:
            patient.phone = contact["phone"]
        if "email" in contact:
            patient.email = contact["email"]
        if "address_line1" in contact:
            patient.address_line1 = contact["address_line1"]
        if "address_line2" in contact:
            patient.address_line2 = contact["address_line2"]
        if "city" in contact:
            patient.city = contact["city"]
        if "state" in contact:
            patient.state = contact["state"]
        if "zip_code" in contact:
            patient.zip_code = contact["zip_code"]
        if "country" in contact:
            patient.country = contact["country"]

    if emergency := update_payload.get("emergency_contact"):
        if "name" in emergency:
            patient.emergency_contact_name = emergency["name"]
        if "phone" in emergency:
            patient.emergency_contact_phone = emergency["phone"]
        if "relationship" in emergency:
            patient.emergency_contact_relationship = emergency["relationship"]
        if "email" in emergency:
            patient.emergency_contact_email = emergency["email"]

    if insurance := update_payload.get("insurance_information"):
        if "insurance_provider" in insurance:
            patient.insurance_provider = insurance["insurance_provider"]
        if "policy_number" in insurance:
            patient.insurance_policy_number = insurance["policy_number"]
        if "group_number" in insurance:
            patient.insurance_group_number = insurance["group_number"]
        if "expiry" in insurance:
            patient.insurance_expiry = parse_datetime(insurance["expiry"])

    if prev_hospital := update_payload.get("previous_hospital_information"):
        if "previously_treated" in prev_hospital:
            patient.previously_treated = prev_hospital["previously_treated"]
        if "hospital_name" in prev_hospital:
            patient.previous_hospital_name = prev_hospital["hospital_name"]
        if "previous_diagnosis" in prev_hospital:
            patient.previous_diagnosis = prev_hospital["previous_diagnosis"]
        if "treatment_received" in prev_hospital:
            patient.previous_treatment_received = prev_hospital["treatment_received"]
        if "last_visit_date" in prev_hospital:
            patient.previous_last_visit_date = parse_date(prev_hospital["last_visit_date"])
        if "medical_records_available" in prev_hospital:
            patient.previous_medical_records_available = prev_hospital["medical_records_available"]
        if "city" in prev_hospital:
            patient.previous_hospital_city = prev_hospital["city"]
        if "state" in prev_hospital:
            patient.previous_hospital_state = prev_hospital["state"]
        if "previous_mrn" in prev_hospital:
            patient.previous_hospital_mrn = prev_hospital["previous_mrn"]

    if consent := update_payload.get("consent_information"):
        if "ai_assist_consent" in consent:
            patient.ai_assist_consent = consent["ai_assist_consent"]
        if "data_sharing_consent" in consent:
            patient.data_sharing_consent = consent["data_sharing_consent"]
        if "research_participation_consent" in consent:
            patient.research_participation_consent = consent["research_participation_consent"]
        if "consent_method" in consent and consent["consent_method"]:
            normalized = normalize_enum_value(consent["consent_method"])
            try:
                patient.consent_method = normalized
            except ValueError:
                raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid consent method: {consent['consent_method']}")
        if "consent_signature" in consent:
            patient.consent_signature = consent["consent_signature"]
        if "consent_timestamp" in consent:
            patient.consent_timestamp = parse_datetime(consent["consent_timestamp"])
            # Ensure naive datetime if parse_datetime didn't catch it (e.g. if it was already a datetime object)
            if patient.consent_timestamp and patient.consent_timestamp.tzinfo is not None:
                patient.consent_timestamp = patient.consent_timestamp.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        if "treatment_consent" in consent:
            patient.treatment_consent = consent["treatment_consent"]
        if "research_consent" in consent:
            patient.research_consent = consent["research_consent"]

    if medical := update_payload.get("medical_information"):
        if "allergies" in medical:
            patient.allergies = medical["allergies"]
        if "current_medications" in medical:
            patient.current_medications = medical["current_medications"]
        if "chronic_conditions" in medical:
            patient.chronic_conditions = medical["chronic_conditions"]
        if "medical_history" in medical:
            patient.medical_history = medical["medical_history"]
        if "height_cm" in medical:
            patient.height_cm = medical["height_cm"]
        if "weight_kg" in medical:
            patient.weight_kg = medical["weight_kg"]
        if "bmi" in medical:
            patient.bmi = medical["bmi"]
        if "smoking_status" in medical:
            patient.smoking_status = medical["smoking_status"]
        if "alcohol_use" in medical:
            patient.alcohol_use = medical["alcohol_use"]

    if clinical := update_payload.get("clinical_data"):
        if "notes" in clinical:
            patient.notes = clinical["notes"]
        if "tags" in clinical:
            patient.tags = clinical["tags"]
        if "priority_level" in clinical:
            patient.priority_level = clinical["priority_level"]

    if status_value := update_payload.get("status"):
        try:
            patient.status = status_value
        except ValueError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid status: {status_value}")

    patient.updated_by = "system"

    try:
        await db.commit()
        await db.refresh(patient)
    except Exception as exc:
        print(f"Database error during update: {exc}")
        import traceback
        traceback.print_exc()
        await db.rollback()
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Database error: {exc}")

    return PatientResponse(**patient.to_dict(include_sensitive=False))


@router.delete("/{patient_id}", status_code=status.HTTP_200_OK)
async def delete_patient(
    patient_id: int,
    permanent: bool = Query(False, description="Permanent delete (cannot be undone)"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Soft delete (archival) by default; permanent delete when requested."""

    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Patient with ID {patient_id} not found")

    if permanent:
        if patient.profile_photo_url:
            delete_patient_photo(patient.profile_photo_url)
        await db.delete(patient)
        message = "Patient permanently deleted"
    else:
        patient.is_deleted = True
        patient.deleted_at = datetime.now()
        patient.status = "archived"
        message = "Patient archived successfully"

    await db.commit()
    return {"success": True, "message": message}


@router.post("/{patient_id}/photo", response_model=PhotoUploadResponse, status_code=status.HTTP_200_OK)
async def upload_patient_photo(
    patient_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> PhotoUploadResponse:
    """Upload or replace a patient's profile photo."""

    result = await db.execute(
        select(Patient).where(and_(Patient.id == patient_id, Patient.is_deleted.is_(False)))
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Patient with ID {patient_id} not found")

    if patient.profile_photo_url:
        delete_patient_photo(patient.profile_photo_url)

    relative_url, filename, error = save_patient_photo(file, patient.patient_id, create_thumbnail=True)
    if error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, error)

    patient.profile_photo_url = relative_url
    patient.profile_photo_filename = file.filename
    cleanup_old_photos(patient.patient_id, keep_latest=2)

    await db.commit()

    thumb_url = relative_url.replace(Path(relative_url).stem, f"{Path(relative_url).stem}_thumb")
    _ = get_image_info(relative_url)  # Trigger metadata generation for diagnostics

    return PhotoUploadResponse(
        success=True,
        message="Photo uploaded successfully",
        photo_url=relative_url,
        filename=filename,
        thumbnail_url=thumb_url,
    )


@router.delete("/{patient_id}/photo", response_model=PhotoDeleteResponse, status_code=status.HTTP_200_OK)
async def delete_patient_photo_endpoint(
    patient_id: int,
    db: AsyncSession = Depends(get_db),
) -> PhotoDeleteResponse:
    """Remove a patient's profile photo from storage."""

    result = await db.execute(
        select(Patient).where(and_(Patient.id == patient_id, Patient.is_deleted.is_(False)))
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Patient with ID {patient_id} not found")

    if not patient.profile_photo_url:
        return PhotoDeleteResponse(success=False, message="No photo to delete")

    success, error = delete_patient_photo(patient.profile_photo_url)
    if not success:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, error or "Failed to delete photo")

    patient.profile_photo_url = None
    patient.profile_photo_filename = None
    await db.commit()

    return PhotoDeleteResponse(success=True, message="Photo deleted successfully")


@router.get("/{patient_id}/photo", response_class=FileResponse)
async def get_patient_photo(
    patient_id: int,
    thumbnail: bool = Query(False, description="Get thumbnail version"),
    db: AsyncSession = Depends(get_db),
):
    """Return the profile photo file for a patient."""

    result = await db.execute(
        select(Patient).where(and_(Patient.id == patient_id, Patient.is_deleted.is_(False)))
    )
    patient = result.scalar_one_or_none()
    if not patient or not patient.profile_photo_url:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found")

    photo_url = patient.profile_photo_url
    if thumbnail:
        photo_url = photo_url.replace(Path(photo_url).stem, f"{Path(photo_url).stem}_thumb")

    photo_path = get_patient_photo_path(photo_url)
    if not photo_path or not photo_path.exists():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo file not found on disk")

    return FileResponse(path=str(photo_path), media_type="image/jpeg", filename=photo_path.name)


@router.get("/stats/overview", response_model=PatientStatsResponse)
async def get_patient_statistics(db: AsyncSession = Depends(get_db)) -> PatientStatsResponse:
    """Basic dashboard metrics for patients."""

    total = (
        await db.execute(select(func.count()).select_from(Patient).where(Patient.is_deleted.is_(False)))
    ).scalar() or 0
    active = (
        await db.execute(
            select(func.count()).select_from(Patient).where(
                and_(Patient.status == "active", Patient.is_deleted.is_(False))
            )
        )
    ).scalar() or 0
    inactive = (
        await db.execute(
            select(func.count()).select_from(Patient).where(
                and_(Patient.status == "inactive", Patient.is_deleted.is_(False))
            )
        )
    ).scalar() or 0
    archived = (
        await db.execute(
            select(func.count()).select_from(Patient).where(
                and_(Patient.status == "archived", Patient.is_deleted.is_(False))
            )
        )
    ).scalar() or 0

    return PatientStatsResponse(
        total_patients=total,
        active_patients=active,
        inactive_patients=inactive,
        archived_patients=archived,
        new_this_month=0,
        avg_profile_completeness=0.0,
        patients_needing_consent_renewal=0,
        vip_patients=0,
    )
