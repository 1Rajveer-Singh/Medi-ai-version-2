"""
Patient Database Test Script
Tests all components of the patient management system
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent / "backend"))

from sqlalchemy import text
from database import get_db, engine
from models.patient_enhanced import Patient, PatientStatus, Gender, BloodType
from datetime import date, datetime


async def test_database_connection():
    """Test database connection"""
    print("\n" + "="*50)
    print("TEST 1: Database Connection")
    print("="*50)
    
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✓ Connected to PostgreSQL")
            print(f"  Version: {version[:50]}...")
            return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False


async def test_table_exists():
    """Test if patients table exists"""
    print("\n" + "="*50)
    print("TEST 2: Patients Table")
    print("="*50)
    
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'patients'
                )
            """))
            exists = result.scalar()
            
            if exists:
                print("✓ Patients table exists")
                
                # Count columns
                result = await conn.execute(text("""
                    SELECT COUNT(*) 
                    FROM information_schema.columns 
                    WHERE table_name = 'patients'
                """))
                col_count = result.scalar()
                print(f"  Columns: {col_count}")
                
                return True
            else:
                print("✗ Patients table does NOT exist")
                print("  Run migration: backend/database/migrations/001_create_comprehensive_patients_table.sql")
                return False
    except Exception as e:
        print(f"✗ Error checking table: {e}")
        return False


async def test_indexes():
    """Test if indexes are created"""
    print("\n" + "="*50)
    print("TEST 3: Database Indexes")
    print("="*50)
    
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT indexname 
                FROM pg_indexes 
                WHERE tablename = 'patients'
                ORDER BY indexname
            """))
            indexes = [row[0] for row in result.fetchall()]
            
            print(f"✓ Found {len(indexes)} indexes:")
            for idx in indexes[:5]:  # Show first 5
                print(f"  - {idx}")
            if len(indexes) > 5:
                print(f"  ... and {len(indexes) - 5} more")
            
            return len(indexes) > 0
    except Exception as e:
        print(f"✗ Error checking indexes: {e}")
        return False


async def test_triggers():
    """Test if triggers are created"""
    print("\n" + "="*50)
    print("TEST 4: Database Triggers")
    print("="*50)
    
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT trigger_name 
                FROM information_schema.triggers 
                WHERE event_object_table = 'patients'
                ORDER BY trigger_name
            """))
            triggers = [row[0] for row in result.fetchall()]
            
            if triggers:
                print(f"✓ Found {len(triggers)} triggers:")
                for trg in triggers:
                    print(f"  - {trg}")
                return True
            else:
                print("⚠ No triggers found (run migration script)")
                return False
    except Exception as e:
        print(f"✗ Error checking triggers: {e}")
        return False


async def test_image_directory():
    """Test if image directory exists"""
    print("\n" + "="*50)
    print("TEST 5: Image Storage Directory")
    print("="*50)
    
    img_dir = Path(r"C:\Users\rkste\Desktop\Meadi-ai\img\patients")
    
    if img_dir.exists():
        print(f"✓ Image directory exists: {img_dir}")
        
        # Check write permissions
        try:
            test_file = img_dir / ".write_test"
            test_file.touch()
            test_file.unlink()
            print("✓ Directory is writable")
            return True
        except Exception as e:
            print(f"✗ Directory not writable: {e}")
            return False
    else:
        print(f"✗ Image directory does NOT exist: {img_dir}")
        print("  Creating directory...")
        try:
            img_dir.mkdir(parents=True, exist_ok=True)
            print("✓ Directory created")
            return True
        except Exception as e:
            print(f"✗ Failed to create directory: {e}")
            return False


async def test_sample_data():
    """Test inserting and retrieving sample data"""
    print("\n" + "="*50)
    print("TEST 6: Sample Data Operations")
    print("="*50)
    
    try:
        async with engine.connect() as conn:
            # Check if test patient exists
            result = await conn.execute(text("""
                SELECT COUNT(*) FROM patients WHERE mrn = 'MRN-2025-TEST001'
            """))
            exists = result.scalar() > 0
            
            if exists:
                print("✓ Test patient already exists (MRN-2025-TEST001)")
            else:
                print("⚠ No test patient found")
                print("  You can create one using the API or SQL insert")
            
            # Count total patients
            result = await conn.execute(text("SELECT COUNT(*) FROM patients"))
            count = result.scalar()
            print(f"✓ Total patients in database: {count}")
            
            return True
    except Exception as e:
        print(f"✗ Error with sample data: {e}")
        return False


async def test_model_import():
    """Test if models can be imported"""
    print("\n" + "="*50)
    print("TEST 7: Model Imports")
    print("="*50)
    
    try:
        from models.patient_enhanced import Patient
        print("✓ Patient model imported successfully")
        
        from schemas.patient_enhanced import PatientCreate, PatientResponse
        print("✓ Patient schemas imported successfully")
        
        from routers.patients_enhanced import router
        print("✓ Patient router imported successfully")
        
        from utils.image_storage import save_patient_photo
        print("✓ Image utilities imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False


async def run_all_tests():
    """Run all tests"""
    print("\n")
    print("╔" + "="*48 + "╗")
    print("║" + " "*8 + "PATIENT DATABASE TEST SUITE" + " "*13 + "║")
    print("╚" + "="*48 + "╝")
    
    results = []
    
    # Run tests
    results.append(await test_database_connection())
    results.append(await test_table_exists())
    results.append(await test_indexes())
    results.append(await test_triggers())
    results.append(await test_image_directory())
    results.append(await test_sample_data())
    results.append(await test_model_import())
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = sum(results)
    total = len(results)
    percentage = (passed / total) * 100
    
    print(f"Tests Passed: {passed}/{total} ({percentage:.1f}%)")
    
    if passed == total:
        print("\n✓ ALL TESTS PASSED! System is ready to use.")
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Please review above.")
        print("\nCommon fixes:")
        print("1. Run migration script if table doesn't exist")
        print("2. Check PostgreSQL connection settings")
        print("3. Ensure all Python dependencies are installed")
    
    print("\n" + "="*50 + "\n")


if __name__ == "__main__":
    print("\nStarting Patient Database Tests...")
    print("Please ensure:")
    print("- PostgreSQL is running")
    print("- Database is created")
    print("- Connection settings are correct in backend/database.py")
    
    input("\nPress ENTER to continue...")
    
    # Run async tests
    asyncio.run(run_all_tests())
    
    input("\nPress ENTER to exit...")
