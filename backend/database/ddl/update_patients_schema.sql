-- Update patients table schema to match frontend and backend models
-- Adds missing columns for medical info, clinical data, and identity docs

BEGIN;

-- Medical Information
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS blood_type TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS height_cm INTEGER;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS weight_kg NUMERIC(5,2);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS bmi NUMERIC(5,2);
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS smoking_status TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS alcohol_use TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS allergies TEXT[];
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS current_medications JSONB;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS chronic_conditions JSONB;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS medical_history TEXT[];

-- Clinical Data
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS notes TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS tags TEXT[];
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS priority_level TEXT DEFAULT 'normal';

-- Extended Identity Documents
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS identity_type TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS identity_number TEXT;
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS identity_expiry TIMESTAMPTZ;

COMMIT;
