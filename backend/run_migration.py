"""
Database Migration Runner
Applies the comprehensive patient table migration using asyncpg directly
"""
import asyncio
import asyncpg
import sys
import os
import re
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def split_sql_statements(sql_content):
    """
    Split SQL into executable statements
    Handles functions with $$ delimiters correctly
    """
    # Remove single-line comments
    lines = []
    for line in sql_content.split('\n'):
        # Remove comment part but keep the rest of the line
        if '--' in line:
            code_part = line.split('--')[0]
            if code_part.strip():
                lines.append(code_part)
        elif line.strip():
            lines.append(line)
    
    sql_content = '\n'.join(lines)
    
    # Split by semicolons, but respect $$ boundaries
    statements = []
    current = []
    in_dollar_quote = False
    
    for line in sql_content.split('\n'):
        line = line.strip()
        if not line:
            continue
        
        # Count $$ occurrences
        if '$$' in line:
            in_dollar_quote = not in_dollar_quote
        
        current.append(line)
        
        # If we hit a semicolon and not in a function
        if line.endswith(';') and not in_dollar_quote:
            stmt = '\n'.join(current)
            if stmt.strip():
                statements.append(stmt)
            current = []
    
    return statements


async def run_migration():
    """Run the patient table migration"""
    print("\n" + "="*60)
    print("PATIENT TABLE MIGRATION RUNNER (using asyncpg)")
    print("="*60)
    
    # Get database URL
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ DATABASE_URL not found in environment")
        return False
    
    # Convert to asyncpg format
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
    
    migration_file = Path(__file__).parent / "database" / "migrations" / "001_create_comprehensive_patients_table.sql"
    
    if not migration_file.exists():
        print(f"❌ Migration file not found: {migration_file}")
        return False
    
    print(f"\n📄 Reading migration file...")
    sql_content = migration_file.read_text(encoding='utf-8')
    
    print(f"✓ Migration file loaded ({len(sql_content)} characters)")
    
    # Parse statements
    print(f"\n📝 Parsing SQL statements...")
    statements = split_sql_statements(sql_content)
    print(f"✓ Found {len(statements)} statements")
    
    try:
        print(f"\n🔄 Connecting to database...")
        conn = await asyncpg.connect(database_url)
        print(f"✓ Connected successfully")
        
        print(f"\n🔄 Executing migration...")
        print(f"   This may take a few moments...\n")
        
        # Execute each statement
        for i, stmt in enumerate(statements, 1):
            # Show first 60 chars of statement
            preview = stmt[:60].replace('\n', ' ')
            print(f"   [{i:2d}/{len(statements)}] {preview}...")
            
            try:
                await conn.execute(stmt)
            except Exception as e:
                print(f"\n❌ Error in statement {i}:")
                print(f"   {e}")
                print(f"\n   Statement preview: {stmt[:200]}...")
                await conn.close()
                return False
        
        print(f"\n✓ All statements executed successfully!")
        
        print(f"\n✓ All statements executed successfully!")
        
        # Verify table exists
        print(f"\n🔍 Verifying migration...")
        exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'patients'
            )
        """)
        
        if exists:
            print(f"✓ Patients table created successfully")
            
            # Count columns
            col_count = await conn.fetchval("""
                SELECT COUNT(*) 
                FROM information_schema.columns 
                WHERE table_name = 'patients'
            """)
            print(f"  • Columns: {col_count}")
            
            # Count indexes
            idx_count = await conn.fetchval("""
                SELECT COUNT(*) 
                FROM pg_indexes 
                WHERE tablename = 'patients'
            """)
            print(f"  • Indexes: {idx_count}")
            
            # Count triggers
            trg_count = await conn.fetchval("""
                SELECT COUNT(*) 
                FROM information_schema.triggers 
                WHERE event_object_table = 'patients'
            """)
            print(f"  • Triggers: {trg_count}")
            
            # Count sample records
            rec_count = await conn.fetchval("SELECT COUNT(*) FROM patients")
            print(f"  • Sample records: {rec_count}")
            
            await conn.close()
            
            print(f"\n" + "="*60)
            print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
            print("="*60)
            print("\nNext steps:")
            print("1. Start backend: python -m uvicorn main:app --reload")
            print("2. Test API docs: http://localhost:8000/api/v1/docs")
            print("3. Test MRN generation: POST /api/v1/patients/generate-mrn")
            print("\n")
            return True
        else:
            await conn.close()
            print(f"\n❌ Table was not created!")
            return False
            
    except Exception as e:
        print(f"\n❌ Migration failed!")
        print(f"Error: {e}")
        print("\nPlease check:")
        print("1. PostgreSQL is running")
        print("2. Database connection in .env: DATABASE_URL=postgresql://...")
        print("3. Database user has CREATE privileges")
        return False


if __name__ == "__main__":
    print("\n🏥 Meadi-AI Patient Database Migration")
    print("=" * 60)
    
    success = asyncio.run(run_migration())
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
