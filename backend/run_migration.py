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
    
    # Print debug info (masked)
    masked_url = re.sub(r':([^:@]+)@', ':****@', database_url)
    print(f"DEBUG: Using Database URL: {masked_url}")

    # Convert to asyncpg format
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
    
    migrations_dir = Path(__file__).parent / "database" / "migrations"
    migration_files = sorted(migrations_dir.glob("*.sql"))
    
    if not migration_files:
        print(f"❌ No migration files found in: {migrations_dir}")
        return False
    
    print(f"\n🔄 Connecting to database...")
    try:
        conn = await asyncpg.connect(database_url)
        print(f"✓ Connected successfully")
    except Exception as e:
        print(f"\n❌ Connection failed!")
        print(f"Error: {e}")
        return False

    for migration_file in migration_files:
        print(f"\n📄 Processing migration: {migration_file.name}")
        sql_content = migration_file.read_text(encoding='utf-8')
        
        print(f"✓ File loaded ({len(sql_content)} characters)")
        
        # Parse statements
        print(f"📝 Parsing SQL statements...")
        statements = split_sql_statements(sql_content)
        print(f"✓ Found {len(statements)} statements")
        
        print(f"🔄 Executing migration...")
        
        # Execute each statement
        for i, stmt in enumerate(statements, 1):
            # Show first 60 chars of statement
            preview = stmt[:60].replace('\n', ' ')
            print(f"   [{i:2d}/{len(statements)}] {preview}...")
            
            try:
                await conn.execute(stmt)
            except Exception as e:
                print(f"\n❌ Error in statement {i} of {migration_file.name}:")
                print(f"   {e}")
                print(f"\n   Statement preview: {stmt[:200]}...")
                await conn.close()
                return False
        
        print(f"✓ Migration {migration_file.name} completed successfully!")

    print(f"\n✓ All migrations executed successfully!")
    
    # Verify tables exist
    print(f"\n🔍 Verifying tables...")
    tables_to_check = ['patients', 'diagnoses', 'system_metrics', 'notifications', 'audit_logs']
    
    for table in tables_to_check:
        exists = await conn.fetchval(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = '{table}'
            )
        """)
        if exists:
            print(f"✓ Table '{table}' exists")
        else:
            print(f"❌ Table '{table}' MISSING")

    await conn.close()
    
    print(f"\n" + "="*60)
    print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
    print("="*60)
    return True


if __name__ == "__main__":
    print("\n🏥 Meadi-AI Patient Database Migration")
    print("=" * 60)
    
    success = asyncio.run(run_migration())
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
