--
-- PostgreSQL database dump
--

\restrict 53Jb1FvLSYEDw2COKJaaHgDvYv0LUxtj40o7bwfwhe0GmYj3IN6gcuv5vhcXsEF

-- Dumped from database version 16.10
-- Dumped by pg_dump version 16.10

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: patients; Type: TABLE; Schema: public; Owner: meadi_user
--

CREATE TABLE public.patients (
    id integer NOT NULL,
    mrn character varying(50) NOT NULL,
    first_name character varying(100) NOT NULL,
    last_name character varying(100),
    date_of_birth date,
    gender public.gender_type NOT NULL,
    blood_type public.blood_type_enum DEFAULT 'Unknown'::public.blood_type_enum,
    profile_photo_url character varying(500),
    profile_photo_filename character varying(255),
    aadhaar_number character varying(12),
    pan_number character varying(10),
    identity_type character varying(50),
    identity_number character varying(100),
    identity_expiry timestamp without time zone,
    phone character varying(20) NOT NULL,
    email character varying(255),
    address_line1 text,
    address_line2 text,
    city character varying(100),
    state character varying(100),
    zip_code character varying(20),
    country character varying(100) DEFAULT 'India'::character varying,
    address text,
    emergency_contact_name character varying(200),
    emergency_contact_relationship character varying(100),
    emergency_contact_phone character varying(20),
    emergency_contact_email character varying(255),
    insurance_provider character varying(200),
    insurance_policy_number character varying(100),
    insurance_group_number character varying(100),
    insurance_expiry timestamp without time zone,
    previously_treated boolean DEFAULT false,
    previous_hospital_name character varying(200),
    previous_hospital_city character varying(100),
    previous_hospital_state character varying(100),
    previous_hospital_mrn character varying(100),
    previous_diagnosis text,
    previous_treatment_received text,
    previous_last_visit_date date,
    previous_medical_records_available boolean DEFAULT false,
    ai_assist_consent boolean DEFAULT false NOT NULL,
    data_sharing_consent boolean DEFAULT false,
    research_participation_consent boolean DEFAULT false,
    consent_method public.consent_method_type DEFAULT 'digital_signature'::public.consent_method_type,
    consent_signature character varying(200),
    consent_timestamp timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    treatment_consent boolean DEFAULT false,
    research_consent boolean DEFAULT false,
    allergies text[],
    current_medications jsonb,
    chronic_conditions jsonb,
    medical_history text[],
    height_cm integer,
    weight_kg numeric(5,2),
    bmi numeric(5,2),
    smoking_status character varying(50),
    alcohol_use character varying(50),
    notes text,
    tags text[],
    priority_level character varying(20) DEFAULT 'normal'::character varying,
    status public.patient_status DEFAULT 'active'::public.patient_status NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by character varying(100),
    updated_by character varying(100),
    last_visit_date timestamp without time zone,
    last_appointment_date timestamp without time zone,
    next_appointment_date timestamp without time zone,
    registration_date timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    is_vip boolean DEFAULT false,
    preferred_language character varying(50) DEFAULT 'English'::character varying,
    communication_preferences jsonb,
    profile_completeness_score integer DEFAULT 0,
    data_verification_status character varying(50) DEFAULT 'pending'::character varying,
    deleted_at timestamp without time zone,
    is_deleted boolean DEFAULT false,
    search_vector tsvector,
    emergency_contact jsonb,
    insurance jsonb,
    previous_hospital jsonb,
    consent jsonb,
    CONSTRAINT patients_mrn_format CHECK (((mrn)::text ~ '^MRN-[0-9]{4}-[0-9]{6}$'::text))
);


ALTER TABLE public.patients OWNER TO meadi_user;

--
-- Name: TABLE patients; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON TABLE public.patients IS 'Comprehensive patient records table for Meadi-AI medical system';


--
-- Name: COLUMN patients.mrn; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.mrn IS 'Medical Record Number - Unique identifier (e.g., MRN-2025-123456789)';


--
-- Name: COLUMN patients.profile_photo_url; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.profile_photo_url IS 'Relative path to profile photo in img folder (e.g., img/patients/MRN-2025-123456789.jpg)';


--
-- Name: COLUMN patients.aadhaar_number; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.aadhaar_number IS '12-digit Aadhaar number (Indian national ID)';


--
-- Name: COLUMN patients.pan_number; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.pan_number IS 'PAN card number (ABCDE1234F format)';


--
-- Name: COLUMN patients.ai_assist_consent; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.ai_assist_consent IS 'Required consent for AI-assisted medical analysis';


--
-- Name: COLUMN patients.profile_completeness_score; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.profile_completeness_score IS 'Auto-calculated score (0-100) indicating profile completeness';


--
-- Name: COLUMN patients.search_vector; Type: COMMENT; Schema: public; Owner: meadi_user
--

COMMENT ON COLUMN public.patients.search_vector IS 'Full-text search vector for fast patient search';


--
-- Name: patients_id_seq; Type: SEQUENCE; Schema: public; Owner: meadi_user
--

CREATE SEQUENCE public.patients_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.patients_id_seq OWNER TO meadi_user;

--
-- Name: patients_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: meadi_user
--

ALTER SEQUENCE public.patients_id_seq OWNED BY public.patients.id;


--
-- Name: patients id; Type: DEFAULT; Schema: public; Owner: meadi_user
--

ALTER TABLE ONLY public.patients ALTER COLUMN id SET DEFAULT nextval('public.patients_id_seq'::regclass);


--
-- Data for Name: patients; Type: TABLE DATA; Schema: public; Owner: meadi_user
--

COPY public.patients (id, mrn, first_name, last_name, date_of_birth, gender, blood_type, profile_photo_url, profile_photo_filename, aadhaar_number, pan_number, identity_type, identity_number, identity_expiry, phone, email, address_line1, address_line2, city, state, zip_code, country, address, emergency_contact_name, emergency_contact_relationship, emergency_contact_phone, emergency_contact_email, insurance_provider, insurance_policy_number, insurance_group_number, insurance_expiry, previously_treated, previous_hospital_name, previous_hospital_city, previous_hospital_state, previous_hospital_mrn, previous_diagnosis, previous_treatment_received, previous_last_visit_date, previous_medical_records_available, ai_assist_consent, data_sharing_consent, research_participation_consent, consent_method, consent_signature, consent_timestamp, treatment_consent, research_consent, allergies, current_medications, chronic_conditions, medical_history, height_cm, weight_kg, bmi, smoking_status, alcohol_use, notes, tags, priority_level, status, created_at, updated_at, created_by, updated_by, last_visit_date, last_appointment_date, next_appointment_date, registration_date, is_vip, preferred_language, communication_preferences, profile_completeness_score, data_verification_status, deleted_at, is_deleted, search_vector, emergency_contact, insurance, previous_hospital, consent) FROM stdin;
1	MRN-2025-000001	John	Doe	1985-06-15	male	O+	\N	\N	\N	\N	\N	\N	\N	+91-9876543210	john.doe@example.com	123 Main Street	\N	Mumbai	Maharashtra	400001	India	\N	Jane Doe	Spouse	+91-9876543211	\N	\N	\N	\N	\N	f	\N	\N	\N	\N	\N	\N	\N	f	t	f	f	digital_signature	John Doe	2025-11-07 04:43:22.547868	f	f	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	normal	active	2025-11-07 04:43:22.547868	2025-11-07 11:12:39.438676	system	\N	\N	\N	\N	2025-11-07 04:43:22.547868	f	English	\N	64	pending	\N	f	'+91':7B '-000001':3A '-2025':2A '-9876543210':8B 'doe':5A 'john':4A 'john.doe@example.com':6B 'maharashtra':10C 'mrn':1A 'mumbai':9C	{"email": null, "phone": "+91-9876543211", "full_name": "Jane Doe", "relationship": "Spouse"}	\N	\N	{"method": "digital_signature", "timestamp": "2025-11-07T04:43:22.547868", "ai_analysis": true, "data_sharing": false, "signature_name": "John Doe", "research_consent": false, "treatment_consent": false, "research_participation": false}
\.


--
-- Name: patients_id_seq; Type: SEQUENCE SET; Schema: public; Owner: meadi_user
--

SELECT pg_catalog.setval('public.patients_id_seq', 1, true);


--
-- Name: patients patients_mrn_key; Type: CONSTRAINT; Schema: public; Owner: meadi_user
--

ALTER TABLE ONLY public.patients
    ADD CONSTRAINT patients_mrn_key UNIQUE (mrn);


--
-- Name: patients patients_pkey; Type: CONSTRAINT; Schema: public; Owner: meadi_user
--

ALTER TABLE ONLY public.patients
    ADD CONSTRAINT patients_pkey PRIMARY KEY (id);


--
-- Name: idx_patients_aadhaar; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_aadhaar ON public.patients USING btree (aadhaar_number) WHERE (aadhaar_number IS NOT NULL);


--
-- Name: idx_patients_ai_consent; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_ai_consent ON public.patients USING btree (ai_assist_consent);


--
-- Name: idx_patients_city; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_city ON public.patients USING btree (city);


--
-- Name: idx_patients_consent_gin; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_consent_gin ON public.patients USING gin (consent);


--
-- Name: idx_patients_created_at; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_created_at ON public.patients USING btree (created_at);


--
-- Name: idx_patients_data_sharing; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_data_sharing ON public.patients USING btree (data_sharing_consent);


--
-- Name: idx_patients_dob; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_dob ON public.patients USING btree (date_of_birth);


--
-- Name: idx_patients_email; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_email ON public.patients USING btree (email);


--
-- Name: idx_patients_email_lower; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_email_lower ON public.patients USING btree (lower((email)::text));


--
-- Name: idx_patients_emergency_contact_gin; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_emergency_contact_gin ON public.patients USING gin (emergency_contact);


--
-- Name: idx_patients_first_name; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_first_name ON public.patients USING btree (first_name);


--
-- Name: idx_patients_full_name; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_full_name ON public.patients USING btree (first_name, last_name);


--
-- Name: idx_patients_insurance_gin; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_insurance_gin ON public.patients USING gin (insurance);


--
-- Name: idx_patients_last_name; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_last_name ON public.patients USING btree (last_name);


--
-- Name: idx_patients_last_visit; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_last_visit ON public.patients USING btree (last_visit_date);


--
-- Name: idx_patients_mrn; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_mrn ON public.patients USING btree (mrn);


--
-- Name: idx_patients_not_deleted; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_not_deleted ON public.patients USING btree (is_deleted) WHERE (is_deleted = false);


--
-- Name: idx_patients_pan; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_pan ON public.patients USING btree (pan_number) WHERE (pan_number IS NOT NULL);


--
-- Name: idx_patients_phone; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_phone ON public.patients USING btree (phone);


--
-- Name: idx_patients_previous_hospital_gin; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_previous_hospital_gin ON public.patients USING gin (previous_hospital);


--
-- Name: idx_patients_search_vector; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_search_vector ON public.patients USING gin (search_vector);


--
-- Name: idx_patients_state; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_state ON public.patients USING btree (state);


--
-- Name: idx_patients_status; Type: INDEX; Schema: public; Owner: meadi_user
--

CREATE INDEX idx_patients_status ON public.patients USING btree (status);


--
-- Name: patients trg_update_timestamp_patients; Type: TRIGGER; Schema: public; Owner: meadi_user
--

CREATE TRIGGER trg_update_timestamp_patients BEFORE UPDATE ON public.patients FOR EACH ROW EXECUTE FUNCTION public.update_timestamp();


--
-- Name: patients trigger_calculate_profile_completeness; Type: TRIGGER; Schema: public; Owner: meadi_user
--

CREATE TRIGGER trigger_calculate_profile_completeness BEFORE INSERT OR UPDATE ON public.patients FOR EACH ROW EXECUTE FUNCTION public.calculate_profile_completeness();


--
-- Name: patients trigger_update_patients_search_vector; Type: TRIGGER; Schema: public; Owner: meadi_user
--

CREATE TRIGGER trigger_update_patients_search_vector BEFORE INSERT OR UPDATE ON public.patients FOR EACH ROW EXECUTE FUNCTION public.update_patients_search_vector();


--
-- Name: patients trigger_update_patients_updated_at; Type: TRIGGER; Schema: public; Owner: meadi_user
--

CREATE TRIGGER trigger_update_patients_updated_at BEFORE UPDATE ON public.patients FOR EACH ROW EXECUTE FUNCTION public.update_patients_updated_at();


--
-- PostgreSQL database dump complete
--

\unrestrict 53Jb1FvLSYEDw2COKJaaHgDvYv0LUxtj40o7bwfwhe0GmYj3IN6gcuv5vhcXsEF

