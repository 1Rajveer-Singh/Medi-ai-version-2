"""
Seed database with comprehensive test data
This script populates all tables with realistic medical data for testing the complete system
"""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
import random
from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal, engine
from models import (
    Patient, User, MedicalRecord, AnalysisJob, Report, ImagingStudy,
    Notification, AuditLog, SystemMetric, Team, TeamMember, Diagnosis, AgentReport
)
from models.patient import Gender, PatientStatus
from models.user import UserRole, UserStatus
from models.medical_record import RecordType
from models.analysis_job import AnalysisType, AnalysisStatus
from models.report import ReportType, ReportStatus
from models.imaging_study import ImagingModality, StudyStatus
from models.notification import NotificationType, NotificationCategory
from models.audit_log import AuditAction, AuditResource
from models.team import TeamStatus, TeamRole, MemberStatus
from models.diagnosis import DiagnosisStatus, DiagnosisPriority
from models.agent_report import AgentType, AgentStatus
import bcrypt


def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


async def seed_users(session: AsyncSession):
    """Create test users"""
    print("📝 Creating users...")
    
    users_data = [
        {
            "username": "admin",
            "email": "admin@meadi.ai",
            "password_hash": hash_password("admin123"),
            "first_name": "Jennifer",
            "last_name": "Martinez",
            "role": UserRole.ADMIN,
            "status": UserStatus.ACTIVE,
            "specialization": "AI-Enhanced Radiology",
            "department": "Radiology",
            "license_number": "RAD-12345"
        },
        {
            "username": "doctor",
            "email": "doctor@meadi.ai",
            "password_hash": hash_password("doctor123"),
            "first_name": "Michael",
            "last_name": "Chen",
            "role": UserRole.DOCTOR,
            "status": UserStatus.ACTIVE,
            "specialization": "Internal Medicine",
            "department": "Internal Medicine",
            "license_number": "MD-67890"
        },
        {
            "username": "researcher",
            "email": "researcher@meadi.ai",
            "password_hash": hash_password("research123"),
            "first_name": "Sarah",
            "last_name": "Kim",
            "role": UserRole.RESEARCHER,
            "status": UserStatus.ACTIVE,
            "specialization": "Medical Research",
            "department": "Research & Development",
            "license_number": "RES-54321"
        },
        {
            "username": "radiologist",
            "email": "radiologist@meadi.ai",
            "password_hash": hash_password("radio123"),
            "first_name": "Robert",
            "last_name": "Johnson",
            "role": UserRole.RADIOLOGIST,
            "status": UserStatus.ACTIVE,
            "specialization": "Diagnostic Radiology",
            "department": "Radiology",
            "license_number": "RAD-11111"
        },
        {
            "username": "nurse",
            "email": "nurse@meadi.ai",
            "password_hash": hash_password("nurse123"),
            "first_name": "Emily",
            "last_name": "Davis",
            "role": UserRole.NURSE,
            "status": UserStatus.ACTIVE,
            "department": "Emergency Care"
        }
    ]
    
    created_users = []
    for user_data in users_data:
        user = User(**user_data)
        session.add(user)
        created_users.append(user)
    
    await session.flush()
    print(f"✅ Created {len(created_users)} users")
    return created_users


async def seed_patients(session: AsyncSession):
    """Create test patients"""
    print("📝 Creating patients...")
    
    patients_data = [
        {
            "mrn": "MRN-2024-001",
            "first_name": "John",
            "last_name": "Miller",
            "date_of_birth": datetime(1955, 3, 15).date(),
            "gender": Gender.MALE,
            "status": PatientStatus.ACTIVE,
            "email": "john.miller@email.com",
            "phone": "+1 (555) 123-4567",
            "address": "123 Oak Street",
            "city": "Boston",
            "state": "MA",
            "zip_code": "02101",
            "country": "USA",
            "blood_type": "A+",
            "height_cm": 175.0,
            "weight_kg": 82.5,
            "allergies": ["Penicillin", "Latex"],
            "current_medications": {
                "Atorvastatin": "20mg daily",
                "Metoprolol": "50mg twice daily",
                "Lisinopril": "10mg daily"
            },
            "chronic_conditions": ["Hypertension", "High Cholesterol", "Type 2 Diabetes"],
            "emergency_contact_name": "Mary Miller",
            "emergency_contact_phone": "+1 (555) 123-4568",
            "emergency_contact_relationship": "Wife"
        },
        {
            "mrn": "MRN-2024-002",
            "first_name": "Sarah",
            "last_name": "Johnson",
            "date_of_birth": datetime(1979, 7, 22).date(),
            "gender": Gender.FEMALE,
            "status": PatientStatus.ACTIVE,
            "email": "sarah.johnson@email.com",
            "phone": "+1 (555) 987-6543",
            "address": "456 Maple Avenue",
            "city": "New York",
            "state": "NY",
            "zip_code": "10001",
            "country": "USA",
            "blood_type": "O+",
            "height_cm": 165.0,
            "weight_kg": 68.0,
            "allergies": ["Sulfa drugs"],
            "current_medications": {
                "Metformin": "1000mg twice daily",
                "Insulin Glargine": "20 units at bedtime"
            },
            "chronic_conditions": ["Type 2 Diabetes", "Hypothyroidism"],
            "emergency_contact_name": "James Johnson",
            "emergency_contact_phone": "+1 (555) 987-6544",
            "emergency_contact_relationship": "Husband"
        },
        {
            "mrn": "MRN-2024-003",
            "first_name": "Robert",
            "last_name": "Chen",
            "date_of_birth": datetime(1952, 11, 8).date(),
            "gender": Gender.MALE,
            "status": PatientStatus.ACTIVE,
            "email": "robert.chen@email.com",
            "phone": "+1 (555) 456-7890",
            "address": "789 Pine Road",
            "city": "San Francisco",
            "state": "CA",
            "zip_code": "94102",
            "country": "USA",
            "blood_type": "B+",
            "height_cm": 170.0,
            "weight_kg": 75.0,
            "allergies": ["Aspirin"],
            "current_medications": {
                "Albuterol": "2 puffs as needed",
                "Tiotropium": "1 capsule daily",
                "Prednisone": "10mg daily"
            },
            "chronic_conditions": ["COPD", "Asthma"],
            "emergency_contact_name": "Lisa Chen",
            "emergency_contact_phone": "+1 (555) 456-7891",
            "emergency_contact_relationship": "Daughter"
        },
        {
            "mrn": "MRN-2024-004",
            "first_name": "Maria",
            "last_name": "Rodriguez",
            "date_of_birth": datetime(1989, 4, 30).date(),
            "gender": Gender.FEMALE,
            "status": PatientStatus.ACTIVE,
            "email": "maria.rodriguez@email.com",
            "phone": "+1 (555) 321-0987",
            "address": "321 Elm Street",
            "city": "Miami",
            "state": "FL",
            "zip_code": "33101",
            "country": "USA",
            "blood_type": "AB+",
            "height_cm": 160.0,
            "weight_kg": 62.0,
            "allergies": [],
            "current_medications": {
                "Hydroxychloroquine": "200mg twice daily",
                "Prednisone": "5mg daily"
            },
            "chronic_conditions": ["Lupus", "Rheumatoid Arthritis"],
            "emergency_contact_name": "Carlos Rodriguez",
            "emergency_contact_phone": "+1 (555) 321-0988",
            "emergency_contact_relationship": "Brother"
        },
        {
            "mrn": "MRN-2024-005",
            "first_name": "David",
            "last_name": "Thompson",
            "date_of_birth": datetime(1967, 9, 12).date(),
            "gender": Gender.MALE,
            "status": PatientStatus.ACTIVE,
            "email": "david.thompson@email.com",
            "phone": "+1 (555) 654-3210",
            "address": "654 Cedar Drive",
            "city": "Seattle",
            "state": "WA",
            "zip_code": "98101",
            "country": "USA",
            "blood_type": "O-",
            "height_cm": 180.0,
            "weight_kg": 95.0,
            "allergies": ["Iodine contrast"],
            "current_medications": {
                "Warfarin": "5mg daily",
                "Carvedilol": "25mg twice daily",
                "Furosemide": "40mg daily"
            },
            "chronic_conditions": ["Heart Failure", "Atrial Fibrillation"],
            "emergency_contact_name": "Linda Thompson",
            "emergency_contact_phone": "+1 (555) 654-3211",
            "emergency_contact_relationship": "Wife"
        },
        {
            "mrn": "MRN-2024-006",
            "first_name": "Emily",
            "last_name": "Williams",
            "date_of_birth": datetime(1995, 2, 18).date(),
            "gender": Gender.FEMALE,
            "status": PatientStatus.ACTIVE,
            "email": "emily.williams@email.com",
            "phone": "+1 (555) 789-0123",
            "address": "987 Birch Lane",
            "city": "Chicago",
            "state": "IL",
            "zip_code": "60601",
            "country": "USA",
            "blood_type": "A-",
            "height_cm": 168.0,
            "weight_kg": 58.0,
            "allergies": ["Peanuts", "Shellfish"],
            "current_medications": {
                "Sumatriptan": "100mg as needed",
                "Topiramate": "50mg twice daily"
            },
            "chronic_conditions": ["Migraine with Aura"],
            "emergency_contact_name": "Michael Williams",
            "emergency_contact_phone": "+1 (555) 789-0124",
            "emergency_contact_relationship": "Father"
        }
    ]
    
    created_patients = []
    for patient_data in patients_data:
        patient = Patient(**patient_data)
        session.add(patient)
        created_patients.append(patient)
    
    await session.flush()
    print(f"✅ Created {len(created_patients)} patients")
    return created_patients


async def seed_medical_records(session: AsyncSession, patients: list, users: list):
    """Create medical records for patients"""
    print("📝 Creating medical records...")
    
    created_records = []
    
    # Create various types of medical records for each patient
    for patient in patients[:3]:  # First 3 patients get detailed records
        # Diagnosis record
        diagnosis_record = MedicalRecord(
            patient_id=patient.id,
            record_type=RecordType.DIAGNOSIS,
            diagnosis_code="I10",
            diagnosis_name="Essential (primary) hypertension",
            diagnosis_date=datetime.now() - timedelta(days=365),
            notes="Patient diagnosed with essential hypertension. Started on antihypertensive medication."
        )
        created_records.append(diagnosis_record)
        
        # Medication record
        med_record = MedicalRecord(
            patient_id=patient.id,
            record_type=RecordType.MEDICATION,
            medication_name="Lisinopril",
            medication_dosage="10mg",
            medication_frequency="Once daily",
            medication_route="Oral",
            medication_start_date=datetime.now() - timedelta(days=360)
        )
        created_records.append(med_record)
        
        # Vital signs record
        vital_record = MedicalRecord(
            patient_id=patient.id,
            record_type=RecordType.VITAL_SIGNS,
            vital_signs={
                "blood_pressure": "135/85",
                "heart_rate": 78,
                "temperature": 98.6,
                "respiratory_rate": 16,
                "oxygen_saturation": 98
            },
            recorded_at=datetime.now() - timedelta(days=7)
        )
        created_records.append(vital_record)
        
        # Lab result
        lab_record = MedicalRecord(
            patient_id=patient.id,
            record_type=RecordType.LAB_RESULT,
            lab_test_name="Lipid Panel",
            lab_test_value="Total Cholesterol: 220",
            lab_test_unit="mg/dL",
            lab_reference_range="<200 mg/dL",
            lab_status="Abnormal",
            lab_result_data={
                "total_cholesterol": 220,
                "hdl": 45,
                "ldl": 145,
                "triglycerides": 150
            }
        )
        created_records.append(lab_record)
    
    for record in created_records:
        session.add(record)
    
    await session.flush()
    print(f"✅ Created {len(created_records)} medical records")
    return created_records


async def seed_imaging_studies(session: AsyncSession, patients: list):
    """Create imaging studies"""
    print("📝 Creating imaging studies...")
    
    studies_data = [
        {
            "patient_id": patients[0].id,
            "study_instance_uid": "1.2.840.10008.5.1.4.1.1.2.2024.001",
            "modality": ImagingModality.CT,
            "status": StudyStatus.COMPLETED,
            "study_description": "Chest CT with contrast",
            "study_date": datetime.now() - timedelta(days=15),
            "number_of_images": 120,
            "ai_findings": {
                "abnormalities": ["Ground-glass opacity in right lower lobe"],
                "confidence": 0.87,
                "severity": "Moderate"
            },
            "clinical_findings": "Findings suggestive of pneumonia",
            "clinical_impression": "Right lower lobe pneumonia"
        },
        {
            "patient_id": patients[1].id,
            "study_instance_uid": "1.2.840.10008.5.1.4.1.1.4.2024.002",
            "modality": ImagingModality.MRI,
            "status": StudyStatus.COMPLETED,
            "study_description": "Brain MRI without contrast",
            "study_date": datetime.now() - timedelta(days=30),
            "number_of_images": 240,
            "ai_findings": {
                "abnormalities": ["Small white matter lesions"],
                "confidence": 0.92,
                "severity": "Mild"
            },
            "clinical_findings": "Age-appropriate white matter changes",
            "clinical_impression": "No acute intracranial abnormality"
        },
        {
            "patient_id": patients[2].id,
            "study_instance_uid": "1.2.840.10008.5.1.4.1.1.1.2024.003",
            "modality": ImagingModality.XRAY,
            "status": StudyStatus.COMPLETED,
            "study_description": "Chest X-ray PA and Lateral",
            "study_date": datetime.now() - timedelta(days=5),
            "number_of_images": 2,
            "ai_findings": {
                "abnormalities": ["Hyperinflation", "Flattened diaphragm"],
                "confidence": 0.95,
                "severity": "Moderate"
            },
            "clinical_findings": "Findings consistent with COPD",
            "clinical_impression": "Chronic obstructive pulmonary disease"
        }
    ]
    
    created_studies = []
    for study_data in studies_data:
        study = ImagingStudy(**study_data)
        session.add(study)
        created_studies.append(study)
    
    await session.flush()
    print(f"✅ Created {len(created_studies)} imaging studies")
    return created_studies


async def seed_diagnoses(session: AsyncSession, patients: list, imaging_studies: list):
    """Create diagnoses"""
    print("📝 Creating diagnoses...")
    
    diagnoses_data = [
        {
            "patient_id": patients[0].id,
            "status": DiagnosisStatus.COMPLETED,
            "priority": DiagnosisPriority.URGENT,
            "chief_complaint": "Chest pain and shortness of breath",
            "symptoms": ["Chest pain", "Dyspnea", "Fatigue", "Cough"],
            "vital_signs": {
                "blood_pressure": "145/92",
                "heart_rate": 88,
                "temperature": 101.2,
                "respiratory_rate": 22,
                "oxygen_saturation": 94
            },
            "medical_history": "History of hypertension and diabetes",
            "icd_codes": ["J18.9", "I10", "E11.9"],
            "primary_diagnosis": "Pneumonia, unspecified organism",
            "ai_findings": {
                "imaging_abnormalities": ["Right lower lobe consolidation"],
                "clinical_indicators": ["Elevated WBC", "Fever", "Productive cough"],
                "risk_assessment": "Moderate severity pneumonia"
            },
            "ai_confidence": Decimal("0.89"),
            "clinical_findings": "Patient presents with acute onset chest pain and dyspnea. Physical exam reveals decreased breath sounds in right lower lobe.",
            "treatment_plan": "Admit for IV antibiotics (Ceftriaxone 2g daily + Azithromycin 500mg daily). Supportive care with oxygen therapy. Monitor closely.",
            "ordering_physician": "Dr. Michael Chen",
            "follow_up_required": True,
            "follow_up_date": datetime.now() + timedelta(days=7)
        },
        {
            "patient_id": patients[1].id,
            "status": DiagnosisStatus.COMPLETED,
            "priority": DiagnosisPriority.ROUTINE,
            "chief_complaint": "Headaches and visual disturbances",
            "symptoms": ["Headache", "Visual changes", "Nausea"],
            "vital_signs": {
                "blood_pressure": "118/76",
                "heart_rate": 72,
                "temperature": 98.6,
                "respiratory_rate": 14,
                "oxygen_saturation": 99
            },
            "medical_history": "Type 2 diabetes, hypothyroidism",
            "icd_codes": ["G43.109"],
            "primary_diagnosis": "Migraine with aura",
            "ai_findings": {
                "imaging_abnormalities": ["White matter lesions (non-specific)"],
                "clinical_indicators": ["Migraine pattern", "Aura symptoms"],
                "risk_assessment": "Low risk"
            },
            "ai_confidence": Decimal("0.94"),
            "clinical_findings": "Neurological exam normal. MRI shows age-appropriate changes.",
            "treatment_plan": "Continue current migraine prophylaxis. Sumatriptan for acute episodes. Lifestyle modifications discussed.",
            "ordering_physician": "Dr. Jennifer Martinez",
            "follow_up_required": True,
            "follow_up_date": datetime.now() + timedelta(days=90)
        }
    ]
    
    created_diagnoses = []
    for diagnosis_data in diagnoses_data:
        diagnosis = Diagnosis(**diagnosis_data)
        session.add(diagnosis)
        created_diagnoses.append(diagnosis)
    
    await session.flush()
    print(f"✅ Created {len(created_diagnoses)} diagnoses")
    return created_diagnoses


async def seed_analysis_jobs(session: AsyncSession, patients: list, diagnoses: list):
    """Create analysis jobs"""
    print("📝 Creating analysis jobs...")
    
    jobs_data = [
        {
            "patient_id": patients[0].id,
            "analysis_type": AnalysisType.COMPREHENSIVE,
            "status": AnalysisStatus.COMPLETED,
            "priority": 2,
            "imaging_agent_result": {
                "findings": ["Right lower lobe consolidation", "Ground-glass opacity"],
                "confidence": 0.87,
                "severity": "Moderate",
                "recommendation": "Follow-up chest CT in 4-6 weeks"
            },
            "clinical_agent_result": {
                "diagnosis": "Community-acquired pneumonia",
                "confidence": 0.89,
                "treatment": "IV antibiotics + supportive care"
            },
            "drug_agent_result": {
                "interactions": [],
                "warnings": ["Monitor renal function with antibiotics"],
                "recommendations": "Current medication regimen appropriate"
            },
            "progress": 100,
            "current_step": "Analysis completed",
            "processing_time": 145.5,
            "completed_at": datetime.now() - timedelta(days=15)
        },
        {
            "patient_id": patients[1].id,
            "analysis_type": AnalysisType.IMAGING,
            "status": AnalysisStatus.COMPLETED,
            "priority": 1,
            "imaging_agent_result": {
                "findings": ["Small white matter lesions"],
                "confidence": 0.92,
                "severity": "Mild",
                "recommendation": "Routine follow-up"
            },
            "progress": 100,
            "current_step": "Analysis completed",
            "processing_time": 98.2,
            "completed_at": datetime.now() - timedelta(days=30)
        },
        {
            "patient_id": patients[2].id,
            "analysis_type": AnalysisType.COMPREHENSIVE,
            "status": AnalysisStatus.PROCESSING,
            "priority": 1,
            "progress": 65,
            "current_step": "Running drug interaction analysis",
            "queue_time": 5.2,
            "started_at": datetime.now() - timedelta(minutes=3)
        }
    ]
    
    created_jobs = []
    for job_data in jobs_data:
        job = AnalysisJob(**job_data)
        session.add(job)
        created_jobs.append(job)
    
    await session.flush()
    print(f"✅ Created {len(created_jobs)} analysis jobs")
    return created_jobs


async def seed_reports(session: AsyncSession, patients: list, analysis_jobs: list):
    """Create reports"""
    print("📝 Creating reports...")
    
    reports_data = [
        {
            "patient_id": patients[0].id,
            "analysis_job_id": analysis_jobs[0].id,
            "report_type": ReportType.COMPREHENSIVE,
            "title": "Comprehensive Medical Analysis Report - Pneumonia",
            "status": ReportStatus.PUBLISHED,
            "version": 1,
            "filename": f"report_{patients[0].mrn}_comprehensive.pdf",
            "file_path": f"/reports/{patients[0].mrn}/comprehensive_001.pdf",
            "file_size_bytes": 524288,
            "mime_type": "application/pdf",
            "generated_by": "Dr. Michael Chen",
            "reviewed_by": "Dr. Jennifer Martinez",
            "approved_by": "Dr. Jennifer Martinez",
            "approved_at": datetime.now() - timedelta(days=14),
            "is_public": False,
            "access_level": "restricted",
            "download_count": 3
        },
        {
            "patient_id": patients[1].id,
            "analysis_job_id": analysis_jobs[1].id,
            "report_type": ReportType.IMAGING,
            "title": "Brain MRI Analysis Report",
            "status": ReportStatus.PUBLISHED,
            "version": 1,
            "filename": f"report_{patients[1].mrn}_imaging.pdf",
            "file_path": f"/reports/{patients[1].mrn}/imaging_001.pdf",
            "file_size_bytes": 327680,
            "mime_type": "application/pdf",
            "generated_by": "Dr. Jennifer Martinez",
            "reviewed_by": "Dr. Robert Johnson",
            "approved_by": "Dr. Robert Johnson",
            "approved_at": datetime.now() - timedelta(days=29),
            "is_public": False,
            "access_level": "restricted",
            "download_count": 2
        }
    ]
    
    created_reports = []
    for report_data in reports_data:
        report = Report(**report_data)
        session.add(report)
        created_reports.append(report)
    
    await session.flush()
    print(f"✅ Created {len(created_reports)} reports")
    return created_reports


async def seed_notifications(session: AsyncSession, users: list, patients: list):
    """Create notifications"""
    print("📝 Creating notifications...")
    
    notifications_data = [
        {
            "notification_id": f"NOTIF-{datetime.now().timestamp()}-001",
            "user_id": users[1].id,  # Dr. Chen
            "patient_id": patients[0].id,
            "notification_type": NotificationType.CRITICAL,
            "category": NotificationCategory.ALERT,
            "title": "Critical Analysis Complete",
            "message": f"Urgent: Analysis complete for patient {patients[0].first_name} {patients[0].last_name}. Requires immediate attention.",
            "type": NotificationType.CRITICAL,  # Fixed: use 'type' not 'notification_type'
            "priority": 3,
            "is_urgent": True,
            "is_read": True,
            "read_at": datetime.now() - timedelta(days=14),
            "email_sent": True,
            "email_sent_at": datetime.now() - timedelta(days=15),
            "action_url": f"/patients/{patients[0].id}/analysis"
        },
        {
            "notification_id": f"NOTIF-{datetime.now().timestamp()}-002",
            "user_id": users[0].id,  # Dr. Martinez
            "patient_id": patients[1].id,
            "type": NotificationType.INFO,
            "category": NotificationCategory.ANALYSIS,
            "title": "Imaging Analysis Complete",
            "message": f"Brain MRI analysis for patient {patients[1].first_name} {patients[1].last_name} is ready for review.",
            "priority": 1,
            "is_urgent": False,
            "is_read": True,
            "read_at": datetime.now() - timedelta(days=29),
            "email_sent": True,
            "email_sent_at": datetime.now() - timedelta(days=30)
        },
        {
            "notification_id": f"NOTIF-{datetime.now().timestamp()}-003",
            "user_id": users[1].id,
            "type": NotificationType.SUCCESS,
            "category": NotificationCategory.SYSTEM,
            "title": "System Update Complete",
            "message": "The medical AI system has been successfully updated with improved analysis algorithms.",
            "priority": 1,
            "is_urgent": False,
            "is_read": False,
            "email_sent": True,
            "email_sent_at": datetime.now() - timedelta(hours=2)
        }
    ]
    
    created_notifications = []
    for notif_data in notifications_data:
        notification = Notification(**notif_data)
        session.add(notification)
        created_notifications.append(notification)
    
    await session.flush()
    print(f"✅ Created {len(created_notifications)} notifications")
    return created_notifications


async def seed_teams(session: AsyncSession, users: list):
    """Create teams and team members"""
    print("📝 Creating teams...")
    
    teams_data = [
        {
            "team_id": "TEAM-RAD-001",
            "name": "Radiology Department",
            "description": "AI-Enhanced Radiology Team",
            "status": TeamStatus.ACTIVE,
            "settings": {
                "auto_assign_cases": True,
                "notification_preferences": "immediate",
                "collaboration_mode": "real-time"
            }
        },
        {
            "team_id": "TEAM-INT-001",
            "name": "Internal Medicine",
            "description": "Internal Medicine Clinical Team",
            "status": TeamStatus.ACTIVE,
            "settings": {
                "auto_assign_cases": True,
                "notification_preferences": "daily_summary",
                "collaboration_mode": "standard"
            }
        }
    ]
    
    created_teams = []
    for team_data in teams_data:
        team = Team(**team_data)
        session.add(team)
        created_teams.append(team)
    
    await session.flush()
    
    # Create team members
    members_data = [
        {
            "team_id": created_teams[0].id,
            "user_id": users[0].id,  # Dr. Martinez
            "role": TeamRole.OWNER,
            "status": MemberStatus.ACTIVE,
            "permissions": {"can_approve": True, "can_assign": True, "can_review": True}
        },
        {
            "team_id": created_teams[0].id,
            "user_id": users[3].id,  # Dr. Johnson
            "role": TeamRole.ADMIN,
            "status": MemberStatus.ACTIVE,
            "permissions": {"can_approve": True, "can_assign": True, "can_review": True}
        },
        {
            "team_id": created_teams[1].id,
            "user_id": users[1].id,  # Dr. Chen
            "role": TeamRole.OWNER,
            "status": MemberStatus.ACTIVE,
            "permissions": {"can_approve": True, "can_assign": True, "can_review": True}
        },
        {
            "team_id": created_teams[1].id,
            "user_id": users[4].id,  # Emily Davis (Nurse)
            "role": TeamRole.MEMBER,
            "status": MemberStatus.ACTIVE,
            "permissions": {"can_review": True}
        }
    ]
    
    for member_data in members_data:
        member = TeamMember(**member_data)
        session.add(member)
    
    await session.flush()
    print(f"✅ Created {len(created_teams)} teams with {len(members_data)} members")
    return created_teams


async def seed_system_metrics(session: AsyncSession):
    """Create system metrics"""
    print("📝 Creating system metrics...")
    
    # Create metrics for the last 7 days
    metrics = []
    for days_ago in range(7, 0, -1):
        timestamp = datetime.now() - timedelta(days=days_ago)
        
        # API metrics
        api_metric = SystemMetric(
            metric_type="api_performance",
            metric_name="response_time",
            service="api",
            endpoint="/api/v1/analysis",
            http_method="POST",
            response_time_ms=random.randint(50, 200),
            status_code=200,
            is_healthy=True,
            created_at=timestamp
        )
        metrics.append(api_metric)
        
        # Celery metrics
        celery_metric = SystemMetric(
            metric_type="celery_performance",
            metric_name="task_completion",
            service="celery",
            queue_length=random.randint(0, 5),
            active_tasks=random.randint(1, 3),
            completed_tasks=random.randint(10, 50),
            failed_tasks=random.randint(0, 2),
            avg_task_duration=random.uniform(45.0, 180.0),
            is_healthy=True,
            created_at=timestamp
        )
        metrics.append(celery_metric)
        
        # Database metrics
        db_metric = SystemMetric(
            metric_type="database_performance",
            metric_name="query_performance",
            service="database",
            query_count=random.randint(100, 500),
            slow_query_count=random.randint(0, 5),
            connection_pool_size=10,
            active_connections=random.randint(2, 8),
            is_healthy=True,
            created_at=timestamp
        )
        metrics.append(db_metric)
    
    for metric in metrics:
        session.add(metric)
    
    await session.flush()
    print(f"✅ Created {len(metrics)} system metrics")
    return metrics


async def seed_all():
    """Seed all tables with test data"""
    print("\n🌱 Starting database seeding...\n")
    
    async with AsyncSessionLocal() as session:
        try:
            # Seed in order of dependencies
            users = await seed_users(session)
            patients = await seed_patients(session)
            medical_records = await seed_medical_records(session, patients, users)
            imaging_studies = await seed_imaging_studies(session, patients)
            diagnoses = await seed_diagnoses(session, patients, imaging_studies)
            analysis_jobs = await seed_analysis_jobs(session, patients, diagnoses)
            reports = await seed_reports(session, patients, analysis_jobs)
            notifications = await seed_notifications(session, users, patients)
            teams = await seed_teams(session, users)
            metrics = await seed_system_metrics(session)
            
            # Commit all changes
            await session.commit()
            
            print("\n" + "="*60)
            print("✅ DATABASE SEEDING COMPLETED SUCCESSFULLY!")
            print("="*60)
            print(f"\n📊 Summary:")
            print(f"   • {len(users)} users created")
            print(f"   • {len(patients)} patients created")
            print(f"   • {len(medical_records)} medical records created")
            print(f"   • {len(imaging_studies)} imaging studies created")
            print(f"   • {len(diagnoses)} diagnoses created")
            print(f"   • {len(analysis_jobs)} analysis jobs created")
            print(f"   • {len(reports)} reports created")
            print(f"   • {len(notifications)} notifications created")
            print(f"   • {len(teams)} teams created")
            print(f"   • {len(metrics)} system metrics created")
            print("\n🔐 Demo Credentials:")
            print("   • Admin: admin@meadi.ai / admin123")
            print("   • Doctor: doctor@meadi.ai / doctor123")
            print("   • Researcher: researcher@meadi.ai / research123")
            print("   • Radiologist: radiologist@meadi.ai / radio123")
            print("   • Nurse: nurse@meadi.ai / nurse123")
            print("\n✅ You can now test the frontend with real database data!")
            print("="*60 + "\n")
            
        except Exception as e:
            await session.rollback()
            print(f"\n❌ Error seeding database: {e}")
            import traceback
            traceback.print_exc()
            raise


if __name__ == "__main__":
    asyncio.run(seed_all())
