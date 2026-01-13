-- Migration 001: Enable PostgreSQL Extensions
-- Run this first in Supabase SQL Editor

-- Enable pgvector for embeddings and semantic search
CREATE EXTENSION IF NOT EXISTS vector;

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
