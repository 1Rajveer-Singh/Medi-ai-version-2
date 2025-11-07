"""
Simple database seeding - Only essential data for testing frontend
"""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
import random
from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal
from models import Patient, User
from models.patient import Gender, PatientStatus
from models.user import UserRole, UserStatus
import bcrypt


def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


async def seed_all():
    """Seed essential test data"""
    print("\n🌱 Starting simple database seeding...\n")
    
    async with AsyncSessionLocal() as session:
        try:
            # Create 5 users
            print("📝 Creating users...")
            users = [
                User(username="admin", email="admin@meadi.ai", password_hash=hash_password("admin123"),
                     first_name="Jennifer", last_name="Martinez", role=UserRole.ADMIN, status=UserStatus.ACTIVE,
                     specialization="AI-Enhanced Radiology", department="Radiology"),
                User(username="doctor", email="doctor@meadi.ai", password_hash=hash_password("doctor123"),
                     first_name="Michael", last_name="Chen", role=UserRole.DOCTOR, status=UserStatus.ACTIVE,
                     specialization="Internal Medicine", department="Internal Medicine"),
                User(username="researcher", email="researcher@meadi.ai", password_hash=hash_password("research123"),
                     first_name="Sarah", last_name="Kim", role=UserRole.RESEARCHER, status=UserStatus.ACTIVE,
                     specialization="Medical Research", department="Research & Development"),
                User(username="radiologist", email="radiologist@meadi.ai", password_hash=hash_password("radio123"),
                     first_name="Robert", last_name="Johnson", role=UserRole.RADIOLOGIST, status=UserStatus.ACTIVE,
                     specialization="Diagnostic Radiology", department="Radiology"),
                User(username="nurse", email="nurse@meadi.ai", password_hash=hash_password("nurse123"),
                     first_name="Emily", last_name="Davis", role=UserRole.NURSE, status=UserStatus.ACTIVE,
                     department="Emergency Care")
            ]
            for user in users:
                session.add(user)
            await session.flush()
            print(f"✅ Created {len(users)} users")
            
            # Create 6 patients
            print("📝 Creating patients...")
            patients = [
                Patient(
                    mrn="MRN-2024-001", first_name="John", last_name="Miller",
                    date_of_birth=datetime(1955, 3, 15).date(), gender=Gender.MALE,
                    status=PatientStatus.ACTIVE, email="john.miller@email.com",
                    phone="+1 (555) 123-4567", address="123 Oak Street",
                    city="Boston", state="MA", zip_code="02101", country="USA",
                    blood_type="A+", height_cm=175.0, weight_kg=82.5,
                    allergies=["Penicillin", "Latex"],
                    current_medications={"Atorvastatin": "20mg daily", "Metoprolol": "50mg twice daily"},
                    chronic_conditions=["Hypertension", "Type 2 Diabetes"],
                    emergency_contact_name="Mary Miller", emergency_contact_phone="+1 (555) 123-4568",
                    emergency_contact_relationship="Wife"
                ),
                Patient(
                    mrn="MRN-2024-002", first_name="Sarah", last_name="Johnson",
                    date_of_birth=datetime(1979, 7, 22).date(), gender=Gender.FEMALE,
                    status=PatientStatus.ACTIVE, email="sarah.johnson@email.com",
                    phone="+1 (555) 987-6543", address="456 Maple Avenue",
                    city="New York", state="NY", zip_code="10001", country="USA",
                    blood_type="O+", height_cm=165.0, weight_kg=68.0,
                    allergies=["Sulfa drugs"],
                    current_medications={"Metformin": "1000mg twice daily", "Insulin Glargine": "20 units at bedtime"},
                    chronic_conditions=["Type 2 Diabetes", "Hypothyroidism"],
                    emergency_contact_name="James Johnson", emergency_contact_phone="+1 (555) 987-6544",
                    emergency_contact_relationship="Husband"
                ),
                Patient(
                    mrn="MRN-2024-003", first_name="Robert", last_name="Chen",
                    date_of_birth=datetime(1952, 11, 8).date(), gender=Gender.MALE,
                    status=PatientStatus.ACTIVE, email="robert.chen@email.com",
                    phone="+1 (555) 456-7890", address="789 Pine Road",
                    city="San Francisco", state="CA", zip_code="94102", country="USA",
                    blood_type="B+", height_cm=170.0, weight_kg=75.0,
                    allergies=["Aspirin"],
                    current_medications={"Albuterol": "2 puffs as needed", "Tiotropium": "1 capsule daily"},
                    chronic_conditions=["COPD", "Asthma"],
                    emergency_contact_name="Lisa Chen", emergency_contact_phone="+1 (555) 456-7891",
                    emergency_contact_relationship="Daughter"
                ),
                Patient(
                    mrn="MRN-2024-004", first_name="Maria", last_name="Rodriguez",
                    date_of_birth=datetime(1989, 4, 30).date(), gender=Gender.FEMALE,
                    status=PatientStatus.ACTIVE, email="maria.rodriguez@email.com",
                    phone="+1 (555) 321-0987", address="321 Elm Street",
                    city="Miami", state="FL", zip_code="33101", country="USA",
                    blood_type="AB+", height_cm=160.0, weight_kg=62.0,
                    current_medications={"Hydroxychloroquine": "200mg twice daily"},
                    chronic_conditions=["Lupus", "Rheumatoid Arthritis"],
                    emergency_contact_name="Carlos Rodriguez", emergency_contact_phone="+1 (555) 321-0988",
                    emergency_contact_relationship="Brother"
                ),
                Patient(
                    mrn="MRN-2024-005", first_name="David", last_name="Thompson",
                    date_of_birth=datetime(1967, 9, 12).date(), gender=Gender.MALE,
                    status=PatientStatus.ACTIVE, email="david.thompson@email.com",
                    phone="+1 (555) 654-3210", address="654 Cedar Drive",
                    city="Seattle", state="WA", zip_code="98101", country="USA",
                    blood_type="O-", height_cm=180.0, weight_kg=95.0,
                    allergies=["Iodine contrast"],
                    current_medications={"Warfarin": "5mg daily", "Carvedilol": "25mg twice daily"},
                    chronic_conditions=["Heart Failure", "Atrial Fibrillation"],
                    emergency_contact_name="Linda Thompson", emergency_contact_phone="+1 (555) 654-3211",
                    emergency_contact_relationship="Wife"
                ),
                Patient(
                    mrn="MRN-2024-006", first_name="Emily", last_name="Williams",
                    date_of_birth=datetime(1995, 2, 18).date(), gender=Gender.FEMALE,
                    status=PatientStatus.ACTIVE, email="emily.williams@email.com",
                    phone="+1 (555) 789-0123", address="987 Birch Lane",
                    city="Chicago", state="IL", zip_code="60601", country="USA",
                    blood_type="A-", height_cm=168.0, weight_kg=58.0,
                    allergies=["Peanuts", "Shellfish"],
                    current_medications={"Sumatriptan": "100mg as needed", "Topiramate": "50mg twice daily"},
                    chronic_conditions=["Migraine with Aura"],
                    emergency_contact_name="Michael Williams", emergency_contact_phone="+1 (555) 789-0124",
                    emergency_contact_relationship="Father"
                )
            ]
            for patient in patients:
                session.add(patient)
            await session.flush()
            print(f"✅ Created {len(patients)} patients")
            
            # Commit all changes
            await session.commit()
            
            print("\n" + "="*60)
            print("✅ DATABASE SEEDING COMPLETED SUCCESSFULLY!")
            print("="*60)
            print(f"\n📊 Summary:")
            print(f"   • {len(users)} users created")
            print(f"   • {len(patients)} patients created")
            print("\n🔐 Demo Credentials:")
            print("   • Admin: admin@meadi.ai / admin123")
            print("   • Doctor: doctor@meadi.ai / doctor123")
            print("   • Researcher: researcher@meadi.ai / research123")
            print("   • Radiologist: radiologist@meadi.ai / radio123")
            print("   • Nurse: nurse@meadi.ai / nurse123")
            print("\n✅ Frontend can now retrieve real data from PostgreSQL!")
            print("="*60 + "\n")
            
        except Exception as e:
            await session.rollback()
            print(f"\n❌ Error seeding database: {e}")
            import traceback
            traceback.print_exc()
            raise


if __name__ == "__main__":
    asyncio.run(seed_all())
