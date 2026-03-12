-- VidyaMitra — Supabase PostgreSQL Schema
-- Run this entire file in the Supabase SQL Editor (Project → SQL Editor → New Query → Run)

-- ─── Users ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    username    VARCHAR(50) NOT NULL UNIQUE,
    email       VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT       NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ─── Resumes ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS resumes (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    candidate_name  VARCHAR(200),
    email           VARCHAR(255),
    phone           VARCHAR(30),
    skills          JSONB       NOT NULL DEFAULT '[]',
    education       JSONB       NOT NULL DEFAULT '[]',
    experience      JSONB       NOT NULL DEFAULT '[]',
    overall_score   SMALLINT    CHECK (overall_score BETWEEN 0 AND 100),
    strengths       JSONB               DEFAULT '[]',
    improvements    JSONB               DEFAULT '[]',
    raw_text        TEXT,
    parsed_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ─── Skill Evaluations ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS skill_evaluations (
    id                      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id                 UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    resume_id               UUID        REFERENCES resumes(id) ON DELETE SET NULL,
    job_role                VARCHAR(200) NOT NULL,
    skill_match_percentage  SMALLINT    CHECK (skill_match_percentage BETWEEN 0 AND 100),
    matched_skills          JSONB               DEFAULT '[]',
    skill_gaps              JSONB               DEFAULT '[]',
    eligibility_level       VARCHAR(50),
    recommendation          TEXT,
    evaluated_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ─── Training Plans ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS training_plans (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    evaluation_id   UUID        REFERENCES skill_evaluations(id) ON DELETE SET NULL,
    job_role        VARCHAR(200) NOT NULL,
    total_weeks     SMALLINT    NOT NULL,
    weeks           JSONB       NOT NULL DEFAULT '[]',
    is_active       BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ─── Quiz Results ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS quiz_results (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    domain          VARCHAR(100) NOT NULL,
    difficulty      VARCHAR(20) NOT NULL,
    total_questions SMALLINT    NOT NULL,
    score           SMALLINT    NOT NULL DEFAULT 0,
    percentage      NUMERIC(5,2)         DEFAULT 0,
    questions       JSONB       NOT NULL DEFAULT '[]',
    submitted_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ─── Interview Sessions ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS interview_sessions (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_role            VARCHAR(200) NOT NULL,
    experience_level    VARCHAR(20),
    total_rounds        SMALLINT    NOT NULL,
    completed_rounds    SMALLINT    NOT NULL DEFAULT 0,
    overall_score       SMALLINT,
    rounds              JSONB               DEFAULT '[]',
    strengths           JSONB               DEFAULT '[]',
    areas_to_improve    JSONB               DEFAULT '[]',
    status              VARCHAR(20) NOT NULL DEFAULT 'in_progress',
    started_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    completed_at        TIMESTAMPTZ
);

-- ─── Progress Records ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS progress_records (
    id                          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id                     UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE UNIQUE,
    quizzes_taken               INTEGER     NOT NULL DEFAULT 0,
    average_quiz_score          NUMERIC(5,2)         DEFAULT 0,
    best_quiz_score             NUMERIC(5,2)         DEFAULT 0,
    interviews_completed        INTEGER     NOT NULL DEFAULT 0,
    average_interview_score     NUMERIC(5,2)         DEFAULT 0,
    training_plan_completion    NUMERIC(5,2)         DEFAULT 0,
    skill_match_improvement     NUMERIC(5,2)         DEFAULT 0,
    last_updated                TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ─── Indexes ─────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_resumes_user_id            ON resumes(user_id);
CREATE INDEX IF NOT EXISTS idx_skill_evaluations_user_id  ON skill_evaluations(user_id);
CREATE INDEX IF NOT EXISTS idx_training_plans_user_id     ON training_plans(user_id);
CREATE INDEX IF NOT EXISTS idx_quiz_results_user_id       ON quiz_results(user_id);
CREATE INDEX IF NOT EXISTS idx_interview_sessions_user_id ON interview_sessions(user_id);

-- ─── Row-Level Security ──────────────────────────────────────────────────────
ALTER TABLE resumes            ENABLE ROW LEVEL SECURITY;
ALTER TABLE skill_evaluations  ENABLE ROW LEVEL SECURITY;
ALTER TABLE training_plans     ENABLE ROW LEVEL SECURITY;
ALTER TABLE quiz_results       ENABLE ROW LEVEL SECURITY;
ALTER TABLE interview_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE progress_records   ENABLE ROW LEVEL SECURITY;
