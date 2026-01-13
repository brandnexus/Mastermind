-- Migration 007: Row Level Security Policies
-- Run after 006_functions.sql

-- Enable RLS on all tables
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE engagements ENABLE ROW LEVEL SECURITY;
ALTER TABLE phases ENABLE ROW LEVEL SECURITY;
ALTER TABLE deliverables ENABLE ROW LEVEL SECURITY;
ALTER TABLE deliverable_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE prompt_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE engagement_summaries ENABLE ROW LEVEL SECURITY;
ALTER TABLE gdrive_sync_log ENABLE ROW LEVEL SECURITY;

-- Organizations: Users can see their own org, admins see all
CREATE POLICY org_select_policy ON organizations
    FOR SELECT USING (
        id IN (SELECT organization_id FROM users WHERE id = auth.uid())
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

CREATE POLICY org_insert_policy ON organizations
    FOR INSERT WITH CHECK (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

CREATE POLICY org_update_policy ON organizations
    FOR UPDATE USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

-- Users: Can see users in same org, admins see all
CREATE POLICY users_select_policy ON users
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

-- Engagements: Org members and consultants can see
CREATE POLICY engagement_select_policy ON engagements
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
        OR lead_consultant_id = auth.uid()
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

CREATE POLICY engagement_insert_policy ON engagements
    FOR INSERT WITH CHECK (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

CREATE POLICY engagement_update_policy ON engagements
    FOR UPDATE USING (
        lead_consultant_id = auth.uid()
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

-- Phases: Same as engagements
CREATE POLICY phases_select_policy ON phases
    FOR SELECT USING (
        engagement_id IN (
            SELECT id FROM engagements WHERE
                organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
                OR lead_consultant_id = auth.uid()
                OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
        )
    );

CREATE POLICY phases_all_policy ON phases
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Deliverables: Same as phases
CREATE POLICY deliverables_select_policy ON deliverables
    FOR SELECT USING (
        engagement_id IN (
            SELECT id FROM engagements WHERE
                organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
                OR lead_consultant_id = auth.uid()
                OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
        )
    );

CREATE POLICY deliverables_all_policy ON deliverables
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- AI Runs: Consultants and admins only
CREATE POLICY ai_runs_policy ON ai_runs
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Documents: Based on engagement access
CREATE POLICY documents_select_policy ON documents
    FOR SELECT USING (
        engagement_id IS NULL
        OR engagement_id IN (
            SELECT id FROM engagements WHERE
                organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
                OR lead_consultant_id = auth.uid()
                OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
        )
    );

CREATE POLICY documents_all_policy ON documents
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Prompt versions: Consultants and admins
CREATE POLICY prompt_versions_policy ON prompt_versions
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Service role bypass for backend operations
CREATE POLICY service_role_bypass ON organizations FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_users ON users FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_engagements ON engagements FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_phases ON phases FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_deliverables ON deliverables FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_ai_runs ON ai_runs FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_documents ON documents FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_chunks ON chunks FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_embeddings ON embeddings FOR ALL TO service_role USING (true);
