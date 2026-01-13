-- Migration 006: Database Functions and Triggers
-- Run after 005_knowledge_base.sql

-- Semantic search function
CREATE OR REPLACE FUNCTION search_embeddings(
    query_embedding vector(1536),
    match_count INT DEFAULT 10,
    filter_engagement_id UUID DEFAULT NULL,
    filter_phase TEXT DEFAULT NULL,
    filter_deliverable_type TEXT DEFAULT NULL,
    filter_source_types TEXT[] DEFAULT NULL
)
RETURNS TABLE (
    chunk_id UUID,
    content TEXT,
    similarity FLOAT,
    metadata JSONB,
    quality_weight DECIMAL
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        e.chunk_id,
        c.content,
        1 - (e.embedding <=> query_embedding) AS similarity,
        c.metadata,
        e.quality_weight
    FROM embeddings e
    JOIN chunks c ON c.id = e.chunk_id
    WHERE
        (filter_engagement_id IS NULL OR e.engagement_id = filter_engagement_id)
        AND (filter_phase IS NULL OR e.phase = filter_phase)
        AND (filter_deliverable_type IS NULL OR e.deliverable_type = filter_deliverable_type)
        AND (filter_source_types IS NULL OR e.source_type = ANY(filter_source_types))
    ORDER BY
        e.embedding <=> query_embedding,
        e.quality_weight DESC
    LIMIT match_count;
END;
$$;

-- Update timestamp trigger function
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply update timestamp triggers
CREATE TRIGGER update_organizations_timestamp
    BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_users_timestamp
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_engagements_timestamp
    BEFORE UPDATE ON engagements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_phases_timestamp
    BEFORE UPDATE ON phases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_deliverables_timestamp
    BEFORE UPDATE ON deliverables
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_documents_timestamp
    BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- Aggregate AI run costs to engagement/phase
CREATE OR REPLACE FUNCTION aggregate_ai_run_costs()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.engagement_id IS NOT NULL THEN
        UPDATE engagements SET
            total_cost = total_cost + COALESCE(NEW.total_cost, 0),
            total_ai_runs = total_ai_runs + 1
        WHERE id = NEW.engagement_id;
    END IF;

    IF NEW.phase_id IS NOT NULL THEN
        UPDATE phases SET
            total_cost = total_cost + COALESCE(NEW.total_cost, 0),
            total_ai_runs = total_ai_runs + 1
        WHERE id = NEW.phase_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_aggregate_costs
    AFTER INSERT ON ai_runs
    FOR EACH ROW EXECUTE FUNCTION aggregate_ai_run_costs();
