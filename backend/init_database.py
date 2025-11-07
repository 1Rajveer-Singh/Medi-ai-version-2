"""
Database initialization script
Creates all tables in PostgreSQL database
"""
import asyncio
import sys
from sqlalchemy import text
from database import engine, Base
from models import (
    Patient, User, MedicalRecord, AnalysisJob, Report,
    ImagingStudy, Notification, AuditLog, SystemMetric,
    Team, TeamMember, Diagnosis, AgentReport
)

async def init_database():
    """Initialize database with all tables"""
    print("🔧 Initializing database...")
    print(f"📍 Database URL: {engine.url}")
    
    try:
        # Drop and recreate schema with CASCADE
        async with engine.begin() as conn:
            print("🗑️  Dropping public schema with CASCADE...")
            await conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            await conn.execute(text("CREATE SCHEMA public"))
            await conn.execute(text("GRANT ALL ON SCHEMA public TO meadi_user"))
            await conn.execute(text("GRANT ALL ON SCHEMA public TO public"))
            
            print("🏗️  Creating tables...")
            await conn.run_sync(Base.metadata.create_all)
        
        print("\n✅ Database initialized successfully!")
        print("\n📊 Created tables:")
        print("   1. patients")
        print("   2. users")
        print("   3. medical_records")
        print("   4. analysis_jobs")
        print("   5. reports")
        print("   6. imaging_studies")
        print("   7. notifications")
        print("   8. audit_logs")
        print("   9. system_metrics")
        print("  10. teams")
        print("  11. team_members")
        print("  12. diagnoses")
        print("  13. agent_reports")
        
        # Verify tables were created
        async with engine.connect() as conn:
            result = await conn.execute(
                Base.metadata.tables['patients'].select().limit(0)
            )
            print("\n🔍 Verification: Successfully connected to database!")
            
    except Exception as e:
        print(f"\n❌ Error initializing database: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(init_database())
