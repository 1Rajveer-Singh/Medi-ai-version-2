#!/usr/bin/env python3
"""
test_tables.py - Validate DDL table structure after creation

Usage:
  python test_tables.py --host localhost --port 5432 --user postgres --password example --database my_database

Requirements:
  pip install psycopg2-binary
"""
import argparse
import sys
import psycopg2
from psycopg2.extras import RealDictCursor


def get_connection(host, port, user, password, database):
    """Connect to PostgreSQL database"""
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        return conn
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        sys.exit(1)


def test_table_exists(cursor, table_name):
    """Check if a table exists"""
    cursor.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = %s
        );
    """, (table_name,))
    exists = cursor.fetchone()[0]
    if exists:
        print(f"✅ Table '{table_name}' exists")
    else:
        print(f"❌ Table '{table_name}' does NOT exist")
    return exists


def test_columns(cursor, table_name, expected_columns):
    """Check if expected columns exist in a table"""
    cursor.execute("""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = %s
        ORDER BY ordinal_position;
    """, (table_name,))
    columns = cursor.fetchall()
    
    column_names = [col[0] for col in columns]
    missing = [col for col in expected_columns if col not in column_names]
    
    if missing:
        print(f"❌ Table '{table_name}' missing columns: {missing}")
        return False
    else:
        print(f"✅ Table '{table_name}' has all expected columns: {len(expected_columns)}")
        return True


def test_constraints(cursor, table_name):
    """Check constraints on a table"""
    cursor.execute("""
        SELECT constraint_name, constraint_type
        FROM information_schema.table_constraints
        WHERE table_schema = 'public' AND table_name = %s;
    """, (table_name,))
    constraints = cursor.fetchall()
    
    if constraints:
        print(f"✅ Table '{table_name}' has {len(constraints)} constraint(s):")
        for name, ctype in constraints:
            print(f"   - {name} ({ctype})")
        return True
    else:
        print(f"⚠️  Table '{table_name}' has no constraints")
        return False


def test_foreign_keys(cursor):
    """Check foreign key relationships"""
    cursor.execute("""
        SELECT
            tc.constraint_name, 
            tc.table_name, 
            kcu.column_name, 
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name
        FROM information_schema.table_constraints AS tc 
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
          AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_schema = 'public';
    """)
    fks = cursor.fetchall()
    
    if fks:
        print(f"✅ Found {len(fks)} foreign key(s):")
        for fk in fks:
            print(f"   - {fk[1]}.{fk[2]} -> {fk[3]}.{fk[4]} ({fk[0]})")
        return True
    else:
        print("⚠️  No foreign keys found")
        return False


def test_indexes(cursor, table_name):
    """Check indexes on a table"""
    cursor.execute("""
        SELECT indexname, indexdef
        FROM pg_indexes
        WHERE tablename = %s AND schemaname = 'public';
    """, (table_name,))
    indexes = cursor.fetchall()
    
    if indexes:
        print(f"✅ Table '{table_name}' has {len(indexes)} index(es):")
        for name, definition in indexes:
            print(f"   - {name}")
        return True
    else:
        print(f"⚠️  Table '{table_name}' has no indexes")
        return False


def test_triggers(cursor, table_name):
    """Check triggers on a table"""
    cursor.execute("""
        SELECT trigger_name, event_manipulation, action_statement
        FROM information_schema.triggers
        WHERE event_object_table = %s AND trigger_schema = 'public';
    """, (table_name,))
    triggers = cursor.fetchall()
    
    if triggers:
        print(f"✅ Table '{table_name}' has {len(triggers)} trigger(s):")
        for name, event, action in triggers:
            print(f"   - {name} ({event})")
        return True
    else:
        print(f"⚠️  Table '{table_name}' has no triggers")
        return False


def main():
    parser = argparse.ArgumentParser(description='Test PostgreSQL DDL tables')
    parser.add_argument('--host', default='localhost', help='Database host')
    parser.add_argument('--port', type=int, default=5432, help='Database port')
    parser.add_argument('--user', default='postgres', help='Database user')
    parser.add_argument('--password', default='example', help='Database password')
    parser.add_argument('--database', default='my_database', help='Database name')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("PostgreSQL DDL Table Validation Test")
    print("=" * 60)
    print(f"Connecting to {args.host}:{args.port}/{args.database} as {args.user}...")
    
    conn = get_connection(args.host, args.port, args.user, args.password, args.database)
    cursor = conn.cursor()
    
    print("\n--- Testing Extension ---")
    cursor.execute("SELECT installed_version FROM pg_available_extensions WHERE name = 'pgcrypto';")
    result = cursor.fetchone()
    if result and result[0]:
        print(f"✅ pgcrypto extension is installed (version {result[0]})")
    else:
        print("❌ pgcrypto extension is NOT installed")
    
    print("\n--- Testing Table: patients ---")
    if test_table_exists(cursor, 'patients'):
        test_columns(cursor, 'patients', [
            'patient_id', 'first_name', 'last_name', 'date_of_birth', 'gender', 'phone',
            'profile_photo_url', 'email', 'aadhaar_number', 'pan_number',
            'address_line1', 'city', 'state', 'zip_code', 'country',
            'emergency_contact', 'insurance', 'previous_hospital', 'consent',
            'created_at', 'updated_at'
        ])
        test_constraints(cursor, 'patients')
        test_indexes(cursor, 'patients')
        test_triggers(cursor, 'patients')
    
    print("\n--- Testing Table: analysis ---")
    if test_table_exists(cursor, 'analysis'):
        test_columns(cursor, 'analysis', [
            'analysis_id', 'patient_id', 'age', 'presenting_symptoms',
            'medical_history', 'current_medications', 'created_at', 'updated_at'
        ])
        test_constraints(cursor, 'analysis')
        test_indexes(cursor, 'analysis')
        test_triggers(cursor, 'analysis')
    
    print("\n--- Testing Table: users ---")
    if test_table_exists(cursor, 'users'):
        test_columns(cursor, 'users', [
            'user_id', 'full_name', 'email', 'password_hash',
            'role', 'is_active', 'created_at', 'updated_at'
        ])
        test_constraints(cursor, 'users')
        test_indexes(cursor, 'users')
        test_triggers(cursor, 'users')
    
    print("\n--- Testing Foreign Keys ---")
    test_foreign_keys(cursor)
    
    print("\n--- Testing Trigger Function ---")
    cursor.execute("""
        SELECT proname FROM pg_proc 
        WHERE proname = 'update_timestamp' AND pronamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'public');
    """)
    if cursor.fetchone():
        print("✅ Trigger function 'update_timestamp' exists")
    else:
        print("❌ Trigger function 'update_timestamp' does NOT exist")
    
    print("\n" + "=" * 60)
    print("Validation complete!")
    print("=" * 60)
    
    cursor.close()
    conn.close()


if __name__ == '__main__':
    main()
