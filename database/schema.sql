-- Historical reference schema.
-- Corresponds to Alembic revision 8ef9ff3bc698.
--
-- This file does not include subsequent migrations.
-- Use `alembic upgrade head` to initialize a fresh
-- database with the latest schema.
BEGIN;

SET
    TIME ZONE 'Asia/Kolkata';

-- =============================================
-- Application Status ENUM
-- =============================================
CREATE TYPE application_status AS ENUM(
    'APPLIED',
    'SHORTLISTED',
    'INTERVIEW',
    'OFFERED',
    'REJECTED',
    'WITHDRAWN'
);

-- =============================================
-- Users
-- =============================================
CREATE TABLE users (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_users_email CHECK (LENGTH(TRIM(email)) > 0),
    CONSTRAINT chk_users_full_name CHECK (LENGTH(TRIM(full_name)) > 0)
);

-- =============================================
-- Companies
-- =============================================
CREATE TABLE companies (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    website TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_companies_name CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT uq_companies_name UNIQUE (name)
);

-- =============================================
-- Applications
-- =============================================
CREATE TABLE applications (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    job_title VARCHAR(255) NOT NULL,
    job_url TEXT,
    status application_status NOT NULL DEFAULT 'APPLIED',
    applied_date DATE NOT NULL,
    salary_expected INTEGER,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_applications_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT,
    CONSTRAINT fk_applications_company FOREIGN KEY (company_id) REFERENCES companies (id) ON DELETE RESTRICT,
    CONSTRAINT chk_applications_job_title CHECK (job_title ~ '[^[:space:]]'),
    CONSTRAINT chk_applications_salary CHECK (salary_expected >= 0)
);

-- =============================================
-- Application Status History
-- =============================================
CREATE TABLE application_status_history (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    application_id INTEGER NOT NULL,
    old_status application_status,
    new_status application_status NOT NULL,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_history_application FOREIGN KEY (application_id) REFERENCES applications (id) ON DELETE CASCADE
);

-- =============================================
-- Interview ENUM Types
-- =============================================
CREATE TYPE interview_type AS ENUM(
    'HR',
    'TECHNICAL',
    'MANAGERIAL',
    'SYSTEM_DESIGN',
    'OTHER'
);

CREATE TYPE interview_status AS ENUM('SCHEDULED', 'COMPLETED', 'CANCELLED');

-- =============================================
-- Interviews
-- =============================================
CREATE TABLE interviews (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    application_id INTEGER NOT NULL,
    round_number INTEGER NOT NULL,
    interview_type interview_type NOT NULL,
    scheduled_at TIMESTAMPTZ NOT NULL,
    duration_minutes INTEGER NOT NULL,
    meeting_url TEXT,
    interviewer_name TEXT,
    feedback TEXT,
    status interview_status NOT NULL DEFAULT 'SCHEDULED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_interviews_application FOREIGN KEY (application_id) REFERENCES applications (id) ON DELETE CASCADE,
    CONSTRAINT uq_interviews_application_round UNIQUE (application_id, round_number),
    CONSTRAINT chk_interviews_round_number CHECK (round_number > 0),
    CONSTRAINT chk_interviews_duration CHECK (duration_minutes > 0)
);

COMMIT;
