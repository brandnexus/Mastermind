-- Migration 005: Knowledge Base Tables
-- Run after 004_ai_operations.sql

-- Documents table
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type TEXT NOT NULL,
    gdrive_file_id TEXT,
    gdrive_folder_id TEXT,
    storage_path TEXT,
    filename TEXT NOT NULL,
    file_type TEXT,
    file_size_bytes INTEGER,
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    title TEXT,
    description TEXT,
    tags TEXT[],
    processing_status TEXT DEFAULT 'pending',
    chunk_count INTEGER,
    industry TEXT,
    company_size TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_documents_source_type ON documents(source_type);
CREATE INDEX idx_documents_engagement ON documents(engagement_id);
CREATE INDEX idx_documents_phase ON documents(phase);
CREATE INDEX idx_documents_deliverable_type ON documents(deliverable_type);
CREATE INDEX idx_documents_quality_weight ON documents(quality_weight DESC);

-- Chunks table
CREATE TABLE chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    metadata JSONB DEFAULT '{}',
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    source_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_chunks_document ON chunks(document_id);
CREATE INDEX idx_chunks_engagement ON chunks(engagement_id);
CREATE INDEX idx_chunks_phase ON chunks(phase);
CREATE INDEX idx_chunks_deliverable_type ON chunks(deliverable_type);

-- Embeddings table (with pgvector)
CREATE TABLE embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chunk_id UUID NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    embedding vector(1536) NOT NULL,
    embedding_model TEXT NOT NULL,
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    source_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_embeddings_vector ON embeddings
USING hnsw (embedding vector_cosine_ops);

CREATE INDEX idx_embeddings_engagement ON embeddings(engagement_id);
CREATE INDEX idx_embeddings_phase ON embeddings(phase);
CREATE INDEX idx_embeddings_source_type ON embeddings(source_type);

-- Engagement summaries table
CREATE TABLE engagement_summaries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID NOT NULL REFERENCES engagements(id),
    phase_id UUID REFERENCES phases(id),
    summary_type TEXT NOT NULL,
    summary_content JSONB NOT NULL,
    is_indexed BOOLEAN DEFAULT FALSE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_engagement_summaries_engagement ON engagement_summaries(engagement_id);
CREATE INDEX idx_engagement_summaries_type ON engagement_summaries(summary_type);

-- Google Drive sync log
CREATE TABLE gdrive_sync_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gdrive_file_id TEXT NOT NULL,
    gdrive_folder_id TEXT,
    filename TEXT,
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    sync_type TEXT NOT NULL,
    sync_status TEXT NOT NULL,
    document_id UUID REFERENCES documents(id),
    error_message TEXT,
    synced_at TIMESTAMPTZ DEFAULT NOW(),
    processing_time_ms INTEGER
);

CREATE INDEX idx_gdrive_sync_file ON gdrive_sync_log(gdrive_file_id);
CREATE INDEX idx_gdrive_sync_engagement ON gdrive_sync_log(engagement_id);
CREATE INDEX idx_gdrive_sync_time ON gdrive_sync_log(synced_at DESC);
