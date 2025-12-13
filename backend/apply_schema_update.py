import os
from sqlalchemy import create_engine, text
from pathlib import Path

# Database connection settings
# Using localhost:5433 as defined in docker-compose.yml for host access
DB_URL = "postgresql+psycopg2://meadi_user:meadi_secure_password_2025@localhost:5433/meadi_db"

def apply_update():
    print(f"Connecting to database at {DB_URL}...")
    try:
        engine = create_engine(DB_URL)
        
        # Read the SQL file
        sql_path = Path(__file__).parent / "database" / "ddl" / "update_patients_schema.sql"
        print(f"Reading SQL from {sql_path}...")
        
        with open(sql_path, "r") as f:
            sql_content = f.read()
            
        # Execute the SQL
        print("Executing schema update...")
        with engine.connect() as conn:
            # Split by semicolon to handle multiple statements if needed, 
            # but sqlalchemy text() can often handle blocks if they are valid.
            # The file uses BEGIN; ... COMMIT; so it should be treated as one block or executed directly.
            # However, sqlalchemy might wrap in its own transaction.
            # Let's try executing the raw content.
            conn.execute(text(sql_content))
            conn.commit()
            
        print("✅ Schema update applied successfully!")
        
    except Exception as e:
        print(f"❌ Error applying schema update: {e}")
        print("Ensure the database container is running and port 5433 is accessible.")

if __name__ == "__main__":
    apply_update()
