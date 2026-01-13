-- Migration 003: Engagement Tables
-- Run after 002_core_tables.sql

-- Engagements table
CREATE TABLE engagements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    name TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    start_date DATE,
    target_end_date DATE,
    actual_end_date DATE,
    current_phase TEXT DEFAULT 'ignite',
    lead_consultant_id UUID REFERENCES users(id),
    gdrive_folder_id TEXT,
    gdrive_folder_url TEXT,
    total_cost DECIMAL(10,2) DEFAULT 0,
    total_ai_runs INTEGER DEFAULT 0,
    config JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_engagements_organization ON engagements(organization_id);
CREATE INDEX idx_engagements_status ON engagements(status);
CREATE INDEX idx_engagements_current_phase ON engagements(current_phase);

-- Phases table
CREATE TABLE phases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID NOT NULL REFERENCES engagements(id) ON DELETE CASCADE,
    phase_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMPTZ,
    approval_notes TEXT,
    total_cost DECIMAL(10,2) DEFAULT 0,
    total_ai_runs INTEGER DEFAULT 0,
    gdrive_inputs_folder_id TEXT,
    gdrive_outputs_folder_id TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(engagement_id, phase_type)
);

CREATE INDEX idx_phases_engagement ON phases(engagement_id);
CREATE INDEX idx_phases_status ON phases(status);

-- Deliverables table
CREATE TABLE deliverables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phase_id UUID NOT NULL REFERENCES phases(id) ON DELETE CASCADE,
    engagement_id UUID NOT NULL REFERENCES engagements(id) ON DELETE CASCADE,
    deliverable_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    content JSONB,
    pdf_storage_path TEXT,
    pptx_storage_path TEXT,
    artifact_url TEXT,
    gdrive_file_id TEXT,
    gdrive_file_url TEXT,
    version INTEGER DEFAULT 1,
    quality_score DECIMAL(3,2),
    feedback TEXT,
    generated_by_run_id UUID,
    generation_cost DECIMAL(10,4),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_deliverables_phase ON deliverables(phase_id);
CREATE INDEX idx_deliverables_engagement ON deliverables(engagement_id);
CREATE INDEX idx_deliverables_type ON deliverables(deliverable_type);
CREATE INDEX idx_deliverables_status ON deliverables(status);

-- Deliverable versions table
CREATE TABLE deliverable_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    deliverable_id UUID NOT NULL REFERENCES deliverables(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    content JSONB NOT NULL,
    pdf_storage_path TEXT,
    pptx_storage_path TEXT,
    change_summary TEXT,
    changed_by UUID REFERENCES users(id),
    generated_by_run_id UUID,
    prompt_version_id UUID,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(deliverable_id, version)
);

CREATE INDEX idx_deliverable_versions_deliverable ON deliverable_versions(deliverable_id);
