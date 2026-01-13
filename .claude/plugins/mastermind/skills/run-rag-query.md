---
name: run-rag-query
description: Test RAG retrieval pipeline with a query to verify knowledge base indexing
tags: [rag, testing, retrieval, embeddings]
version: 1.0.0
---

# Run RAG Query

## Overview
This skill tests the RAG (Retrieval-Augmented Generation) pipeline by running a semantic search query against the knowledge base and showing retrieved results with similarity scores.

## Prerequisites
- Knowledge base documents ingested
- pgvector extension enabled in Supabase
- Embeddings generated and stored

## Usage
```bash
/run-rag-query
```

You'll be prompted for:
- Search query (e.g., "How to assess AI readiness?")
- Phase filter (optional: Ignite, Navigate, Architect, etc.)
- Number of results (default: 5)
- Minimum similarity threshold (default: 0.7)

## What This Skill Does

1. **Executes Semantic Search**:
   - Generates query embedding
   - Searches pgvector index
   - Applies phase filter if specified
   - Returns top-k results

2. **Displays Results**:
   - Document titles and sources
   - Similarity scores (0.0 - 1.0)
   - Quality weights (if applicable)
   - Relevant excerpts/chunks
   - Metadata (phase, deliverable type, rating)

3. **Shows Retrieval Quality**:
   - Highlights high-quality examples (weight 1.0)
   - Shows how quality weighting affects ranking
   - Indicates phase-specific filtering

4. **Outputs to File**:
   - Saves results to `test_outputs/rag_query_{timestamp}.json`
   - Includes full metadata for analysis

## Example Output

```
=== RAG QUERY ===
Query: "How to assess AI readiness?"
Phase filter: Ignite
Top 5 results:

1. [Score: 0.94] AI Readiness Assessment - TechCorp
   Source: knowledge/examples/rated_high/ai_readiness_techcorp.pdf
   Quality weight: 1.0 (High)
   Phase: Ignite
   Excerpt: "To assess AI readiness, evaluate technical infrastructure,
            data maturity, workforce capabilities, and executive buy-in..."

2. [Score: 0.89] Readiness Framework Template
   Source: knowledge/templates/by_phase/ignite/readiness_template.md
   Quality weight: 1.0 (Template)
   Phase: Ignite
   Excerpt: "The assessment framework includes five dimensions..."

3. [Score: 0.85] AI Readiness Checklist
   Source: knowledge/instructions/phase_playbooks/ignite_playbook.md
   Quality weight: 1.0 (Instruction)
   Phase: Ignite
   Excerpt: "Key readiness indicators: 1) Executive sponsorship..."

...

Weighted ranking applied: High-quality examples prioritized
Results saved to: test_outputs/rag_query_20250106_143022.json
```

## Implementation

**Until backend API exists**, this skill will:
1. Show mock retrieval results with realistic scores
2. Demonstrate quality weighting concept
3. Explain phase-specific filtering
4. Provide guidance on implementing `/api/rag/query`

**Once `/api/rag/query` exists**, make actual API calls:
- POST to endpoint with query and filters
- Display real similarity scores
- Show actual retrieved chunks
- Validate relevance of results
