-- DDL: create_tables.sql
-- Purpose: Create patients, analysis, and users tables with constraints, JSONB columns,
-- indexes and timestamp trigger. Optimized for long-term medical record storage.

-- Enable pgcrypto for UUID generation
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Trigger function to update `updated_at` on row UPDATE
CREATE OR REPLACE FUNCTION public.update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ---------------------------
-- Table: patients
-- ---------------------------
CREATE TABLE IF NOT EXISTS public.patients (
  patient_id VARCHAR(20) PRIMARY KEY, -- MRN format: MRN-YYYY-######
  first_name TEXT NOT NULL,
  last_name TEXT,
  date_of_birth DATE NOT NULL,
  gender TEXT NOT NULL,
  phone TEXT NOT NULL,
  profile_photo_url TEXT,
  email TEXT,
  aadhaar_number VARCHAR(12),
  pan_number VARCHAR(10),
  address_line1 TEXT,
  city TEXT,
  state TEXT,
  zip_code TEXT,
  country TEXT,
  emergency_contact JSONB,
  insurance JSONB,
  previous_hospital JSONB,
  consent JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  -- Validation constraints
  CONSTRAINT patients_mrn_format CHECK (patient_id ~ '^MRN-[0-9]{4}-[0-9]{6}$'),
  CONSTRAINT patients_aadhaar_format CHECK (aadhaar_number IS NULL OR aadhaar_number ~ '^[0-9]{12}$'),
  CONSTRAINT patients_pan_format CHECK (pan_number IS NULL OR pan_number ~ '^[A-Za-z]{5}[0-9]{4}[A-Za-z]$')
);

-- GIN indexes for JSONB columns
CREATE INDEX IF NOT EXISTS idx_patients_emergency_contact_gin ON public.patients USING GIN (emergency_contact);
CREATE INDEX IF NOT EXISTS idx_patients_insurance_gin ON public.patients USING GIN (insurance);
CREATE INDEX IF NOT EXISTS idx_patients_previous_hospital_gin ON public.patients USING GIN (previous_hospital);
CREATE INDEX IF NOT EXISTS idx_patients_consent_gin ON public.patients USING GIN (consent);

-- Consider an index on email for lookups (case-insensitive uniqueness is enforced in users table below)
CREATE INDEX IF NOT EXISTS idx_patients_email_lower ON public.patients (LOWER(email));

-- ---------------------------
-- Table: analysis
-- ---------------------------
CREATE TABLE IF NOT EXISTS public.analysis (
  analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  patient_id VARCHAR(20) NOT NULL,
  age INTEGER NOT NULL,
  presenting_symptoms TEXT NOT NULL,
  medical_history TEXT,
  current_medications TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT fk_analysis_patient FOREIGN KEY (patient_id) REFERENCES public.patients(patient_id) ON DELETE RESTRICT
);

-- Index commonly queried columns (e.g., patient_id)
CREATE INDEX IF NOT EXISTS idx_analysis_patient_id ON public.analysis (patient_id);

-- ---------------------------
-- Table: users
-- ---------------------------
CREATE TABLE IF NOT EXISTS public.users (
  user_id SERIAL PRIMARY KEY,
  full_name TEXT NOT NULL,
  email TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'staff',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT users_role_check CHECK (role IN ('admin','doctor','nurse','staff','guest'))
);

-- Case-insensitive unique index for emails
CREATE UNIQUE INDEX IF NOT EXISTS uq_users_email_lower ON public.users (LOWER(email));

-- ---------------------------
-- Attach triggers to update timestamps
-- ---------------------------
CREATE TRIGGER trg_update_timestamp_patients
BEFORE UPDATE ON public.patients
FOR EACH ROW
EXECUTE FUNCTION public.update_timestamp();

CREATE TRIGGER trg_update_timestamp_analysis
BEFORE UPDATE ON public.analysis
FOR EACH ROW
EXECUTE FUNCTION public.update_timestamp();

CREATE TRIGGER trg_update_timestamp_users
BEFORE UPDATE ON public.users
FOR EACH ROW
EXECUTE FUNCTION public.update_timestamp();

-- ---------------------------
-- Notes / Recommendations
-- ---------------------------
-- 1) To run automatically during container init, place this file under
--    /docker-entrypoint-initdb.d/ in the Postgres image or mount
--    backend/database/ddl as a volume to that path in your docker-compose.
-- 2) Use parameterized queries in application code.
-- 3) Consider additional auditing (who/which service changed data) via
--    separate audit tables or an event log for compliance.
-- 4) If you prefer analysis IDs as SERIAL integers instead of UUID,
--    replace `analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid()` with
--    `analysis_id SERIAL PRIMARY KEY`.
