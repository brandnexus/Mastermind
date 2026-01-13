---
name: sync-gdrive
description: Sync files from Google Drive to local knowledge base for RAG ingestion
tags: [google-drive, sync, rag, documents]
version: 1.0.0
---

# Sync Google Drive

## Overview
This skill syncs files from Google Drive folders to the local knowledge base, organizing them by phase and deliverable type for RAG ingestion.

## Prerequisites
- Google Drive MCP configured
- Service account has access to target folders
- Knowledge base structure exists

## Usage
```bash
/sync-gdrive
```

You'll be prompted for:
- Google Drive folder ID or URL
- Target category (templates/examples/instructions)
- Quality rating (for examples: high/medium/low)

## What This Skill Does

1. **Lists Available Folders**:
   - Shows folders the service account can access
   - Displays folder structure

2. **Downloads Files**:
   - Fetches files from selected folder
   - Preserves folder structure
   - Handles various file types (PDF, DOCX, TXT, etc.)

3. **Organizes Locally**:
   - Places files in appropriate `knowledge/` subdirectories
   - Applies naming conventions
   - Tags with metadata (phase, type, quality)

4. **Triggers RAG Ingestion** (when backend ready):
   - Calls ingestion endpoint
   - Generates embeddings
   - Stores in pgvector

5. **Shows Sync Summary**:
   - Files downloaded
   - Files updated
   - Errors encountered
   - Storage usage

## Example Output

```
=== GOOGLE DRIVE SYNC ===

Folder: /Knowledge_Base/Examples/Rated_High
Files found: 12

Downloading:
✓ AI_Readiness_Assessment_TechCorp.pdf → knowledge/examples/rated_high/
✓ State_of_Play_FinanceCo.docx → knowledge/examples/rated_high/
...

Summary:
- Downloaded: 12 files
- Updated: 0 files
- Errors: 0
- Total size: 24.5 MB

RAG Ingestion: ⚠️ Backend not ready (will process once /api/rag/ingest exists)
```

## Implementation

**Using Google Drive MCP** (if available):
- Use MCP tools to list and download files
- Handle authentication via service account JSON

**Fallback** (if MCP not working):
- Provide manual download instructions
- Guide user on folder organization
- Show expected file structure

**When backend ready**:
- Call `/api/rag/ingest` endpoint after downloads
- Show ingestion progress and results
