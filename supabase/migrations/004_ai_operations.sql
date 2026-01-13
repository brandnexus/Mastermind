-- Migration 004: AI Operations Tables
-- Run after 003_engagements.sql

-- Prompt versions table
CREATE TABLE prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prompt_key TEXT NOT NULL,
    version INTEGER NOT NULL,
    system_prompt TEXT NOT NULL,
    user_prompt_template TEXT,
    description TEXT,
    change_notes TEXT,
    subagent TEXT,
    task_type TEXT,
    is_active BOOLEAN DEFAULT FALSE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(prompt_key, version)
);

CREATE INDEX idx_prompt_versions_key ON prompt_versions(prompt_key);
CREATE INDEX idx_prompt_versions_active ON prompt_versions(is_active) WHERE is_active = TRUE;

-- Add FK to deliverable_versions
ALTER TABLE deliverable_versions
ADD CONSTRAINT fk_deliverable_versions_prompt
FOREIGN KEY (prompt_version_id) REFERENCES prompt_versions(id);

-- AI runs table
CREATE TABLE ai_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID REFERENCES engagements(id),
    phase_id UUID REFERENCES phases(id),
    deliverable_id UUID REFERENCES deliverables(id),
    run_type TEXT NOT NULL,
    models_used TEXT[] NOT NULL,
    chairman_model TEXT,
    prompt_version_id UUID REFERENCES prompt_versions(id),
    system_prompt TEXT,
    user_prompt TEXT,
    input_context JSONB,
    raw_outputs JSONB,
    final_output TEXT,
    total_input_tokens INTEGER,
    total_output_tokens INTEGER,
    total_cost DECIMAL(10,6),
    latency_ms INTEGER,
    quality_score DECIMAL(3,2),
    quality_feedback TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    error_message TEXT,
    trace_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_ai_runs_engagement ON ai_runs(engagement_id);
CREATE INDEX idx_ai_runs_phase ON ai_runs(phase_id);
CREATE INDEX idx_ai_runs_deliverable ON ai_runs(deliverable_id);
CREATE INDEX idx_ai_runs_type ON ai_runs(run_type);
CREATE INDEX idx_ai_runs_created ON ai_runs(created_at DESC);

-- Update deliverables FK
ALTER TABLE deliverables
ADD CONSTRAINT fk_deliverables_ai_run
FOREIGN KEY (generated_by_run_id) REFERENCES ai_runs(id);

-- Update deliverable_versions FK
ALTER TABLE deliverable_versions
ADD CONSTRAINT fk_deliverable_versions_ai_run
FOREIGN KEY (generated_by_run_id) REFERENCES ai_runs(id);
