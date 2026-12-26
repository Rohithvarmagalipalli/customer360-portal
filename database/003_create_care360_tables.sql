-- Care360 Stage 2: healthcare tables
-- Patient isolation rule: every patient-owned table carries patient_id and backend queries must filter by authenticated patient_id.

CREATE TABLE IF NOT EXISTS patients (
    patient_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES portal_users(user_id) ON DELETE CASCADE,
    customer_id UUID REFERENCES customers(customer_id) ON DELETE SET NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    date_of_birth DATE,
    phone TEXT,
    email TEXT NOT NULL,
    preferred_language TEXT NOT NULL DEFAULT 'en',
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','PENDING','SUSPENDED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS providers (
    provider_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name TEXT NOT NULL,
    specialty TEXT NOT NULL,
    clinic_name TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    rating NUMERIC(2,1) NOT NULL DEFAULT 4.8,
    accepting_new_patients BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS provider_availability (
    availability_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID NOT NULL REFERENCES providers(provider_id) ON DELETE CASCADE,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN','BOOKED','BLOCKED')),
    UNIQUE(provider_id, starts_at)
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    provider_id UUID NOT NULL REFERENCES providers(provider_id),
    availability_id UUID REFERENCES provider_availability(availability_id),
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    visit_type TEXT NOT NULL DEFAULT 'IN_PERSON' CHECK (visit_type IN ('IN_PERSON','VIDEO','PHONE')),
    reason_category TEXT NOT NULL DEFAULT 'GENERAL',
    status TEXT NOT NULL DEFAULT 'CONFIRMED' CHECK (status IN ('CONFIRMED','RESCHEDULED','CANCELLED','COMPLETED','NO_SHOW')),
    confirmation_email_sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS insurance_policies (
    insurance_policy_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    payer_name TEXT NOT NULL,
    plan_name TEXT,
    member_id_masked TEXT,
    group_number_masked TEXT,
    verification_status TEXT NOT NULL DEFAULT 'PENDING' CHECK (verification_status IN ('PENDING','VERIFIED','NEEDS_ATTENTION','REJECTED')),
    effective_date DATE,
    expiration_date DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS bills (
    bill_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    appointment_id UUID REFERENCES appointments(appointment_id),
    total_charge NUMERIC(12,2) NOT NULL DEFAULT 0,
    insurance_adjustment NUMERIC(12,2) NOT NULL DEFAULT 0,
    insurance_paid NUMERIC(12,2) NOT NULL DEFAULT 0,
    patient_balance NUMERIC(12,2) NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'PENDING_INSURANCE' CHECK (status IN ('PENDING_INSURANCE','PATIENT_BALANCE','PAID_DEMO','DISPUTED')),
    due_date DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS claims (
    claim_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    bill_id UUID REFERENCES bills(bill_id),
    insurance_policy_id UUID REFERENCES insurance_policies(insurance_policy_id),
    claim_number_masked TEXT,
    status TEXT NOT NULL DEFAULT 'SUBMITTED' CHECK (status IN ('SUBMITTED','IN_REVIEW','APPROVED','DENIED','PAID')),
    submitted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS care_readiness_checks (
    readiness_check_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    appointment_id UUID NOT NULL REFERENCES appointments(appointment_id) ON DELETE CASCADE,
    check_key TEXT NOT NULL,
    label TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING','COMPLETE','NEEDS_ATTENTION')),
    weight INTEGER NOT NULL DEFAULT 10,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(appointment_id, check_key)
);

CREATE TABLE IF NOT EXISTS notifications (
    notification_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    channel TEXT NOT NULL DEFAULT 'EMAIL' CHECK (channel IN ('EMAIL','SMS','PORTAL')),
    notification_type TEXT NOT NULL,
    recipient_masked TEXT,
    subject TEXT,
    status TEXT NOT NULL DEFAULT 'QUEUED' CHECK (status IN ('QUEUED','SENT','FAILED')),
    sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS care_journey_events (
    event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    related_entity_type TEXT,
    related_entity_id UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO providers (full_name, specialty, clinic_name, city, state, rating)
VALUES
('Dr. Sarah Johnson','Primary Care','Care360 Plano Clinic','Plano','TX',4.9),
('Dr. Michael Chen','Cardiology','Care360 Dallas Heart Center','Dallas','TX',4.8),
('Dr. Priya Patel','Pediatrics','Care360 Family Clinic','Frisco','TX',4.9),
('Dr. David Williams','Dermatology','Care360 Skin Center','Allen','TX',4.7)
ON CONFLICT DO NOTHING;

SELECT table_name
FROM information_schema.tables
WHERE table_schema='public'
  AND table_name IN ('patients','providers','provider_availability','appointments','insurance_policies','bills','claims','care_readiness_checks','notifications','care_journey_events')
ORDER BY table_name;

SELECT full_name, specialty, clinic_name, city, state FROM providers ORDER BY full_name;
CREATE UNIQUE INDEX IF NOT EXISTS providers_name_clinic_unique
    ON providers (full_name, clinic_name);