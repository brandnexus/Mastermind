---
name: init-mastermind-structure
description: Bootstrap the Mastermind monorepo structure with backend, frontend, and configuration files
tags: [setup, initialization, monorepo]
version: 1.0.0
---

# Initialize Mastermind Structure

## Overview
This skill creates the complete Mastermind project structure including backend (Python/FastAPI), frontend (Next.js), knowledge base folders, and all necessary configuration files.

## Prerequisites
- Working directory should be the Mastermind project root
- Git repository initialized (optional)

## Usage
```bash
/init-mastermind-structure
```

## What This Skill Does

1. **Creates Backend Structure**:
   - `backend/mastermind/` with Python package structure
   - `backend/tests/` for test files
   - `pyproject.toml` with dependencies (FastAPI, Supabase, LlamaIndex, etc.)
   - `alembic.ini` for database migrations

2. **Creates Frontend Structure**:
   - `frontend/src/app/` with Next.js app router
   - `frontend/src/components/` for React components
   - `frontend/src/lib/` for utilities
   - `package.json` with dependencies (Next.js, Supabase, TanStack Query)

3. **Creates Knowledge Base Structure**:
   - `knowledge/templates/by_phase/`
   - `knowledge/templates/by_deliverable/`
   - `knowledge/examples/rated_high/`
   - `knowledge/examples/rated_medium/`
   - `knowledge/examples/rated_low/`
   - `knowledge/instructions/phase_playbooks/`
   - `knowledge/instructions/subagent_prompts/`

4. **Creates Configuration Files**:
   - `.env.example` with all required environment variables
   - `docker-compose.yml` for local development
   - `.gitignore` for both backend and frontend

## Implementation

When this skill is invoked, create all directories and files according to the structure defined in `docs/PROJECT_CONTEXT.md` and `CLAUDE.md`.

Use mock/placeholder content where backend APIs don't exist yet, with clear "TODO: Implement" comments.
