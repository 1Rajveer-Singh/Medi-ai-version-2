-- Migration script to upgrade patients table to match Patient Enhanced model

-- 1. Add flattened columns for Emergency Contact
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS emergency_contact_name VARCHAR(200);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS emergency_contact_relationship VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS emergency_contact_phone VARCHAR(20);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS emergency_contact_email VARCHAR(255);

-- 2. Add flattened columns for Insurance
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS insurance_provider VARCHAR(200);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS insurance_policy_number VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS insurance_group_number VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS insurance_expiry TIMESTAMPTZ;

-- 3. Add flattened columns for Previous Hospital
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previously_treated BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_hospital_name VARCHAR(200);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_hospital_city VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_hospital_state VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_hospital_mrn VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_diagnosis TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_treatment_received TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_last_visit_date DATE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS previous_medical_records_available BOOLEAN DEFAULT FALSE;

-- 4. Add flattened columns for Consent
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS ai_assist_consent BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS data_sharing_consent BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS research_participation_consent BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS consent_method VARCHAR(50);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS consent_signature VARCHAR(200);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS consent_timestamp TIMESTAMPTZ;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS treatment_consent BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS research_consent BOOLEAN DEFAULT FALSE;

-- 5. Add Medical Information
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS allergies TEXT[];
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS current_medications JSONB;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS chronic_conditions JSONB;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS medical_history TEXT[];
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS height_cm INTEGER;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS weight_kg NUMERIC(5, 2);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS bmi NUMERIC(5, 2);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS smoking_status VARCHAR(50);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS alcohol_use VARCHAR(50);

-- 6. Add Clinical Data
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS notes TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS tags TEXT[];
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS priority_level VARCHAR(20) DEFAULT 'normal';

-- 7. Add Metadata & Status
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'active';
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS created_by VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS updated_by VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS last_visit_date TIMESTAMPTZ;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS last_appointment_date TIMESTAMPTZ;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS next_appointment_date TIMESTAMPTZ;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS registration_date TIMESTAMPTZ DEFAULT NOW();
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS is_vip BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS preferred_language VARCHAR(50) DEFAULT 'English';
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS communication_preferences JSONB;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS profile_completeness_score INTEGER DEFAULT 0;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS data_verification_status VARCHAR(50) DEFAULT 'pending';
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMPTZ;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT FALSE;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS search_vector TSVECTOR;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS profile_photo_filename VARCHAR(255);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS address_line2 TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS identity_type VARCHAR(50);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS identity_number VARCHAR(100);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS identity_expiry TIMESTAMPTZ;

-- 8. Add ID column if not exists (create_tables.sql used patient_id as PK, but model uses id as PK)
-- If patient_id is currently PK, we might need to adjust.
-- The model says: id = Column(Integer, primary_key=True, index=True, autoincrement=True)
-- The create_tables.sql says: patient_id VARCHAR(20) PRIMARY KEY
-- This is a conflict. The model expects an integer ID.
-- We should add an integer ID column and make it primary key, and make patient_id unique.

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'patients' AND column_name = 'id') THEN
        ALTER TABLE public.patients DROP CONSTRAINT patients_pkey;
        ALTER TABLE public.patients ADD COLUMN id SERIAL PRIMARY KEY;
        ALTER TABLE public.patients ADD CONSTRAINT patients_patient_id_key UNIQUE (patient_id);
    END IF;
END $$;
