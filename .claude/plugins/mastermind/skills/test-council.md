---
name: test-council
description: Test LLM Council orchestration with sample queries across all tiers
tags: [testing, llm, council, orchestration]
version: 1.0.0
---

# Test Council

## Overview
This skill tests the LLM Council orchestration system with a sample query, showing how Tier 1 (draft), Tier 2 (review), and Tier 3 (synthesis) work together.

## Prerequisites
- OpenRouter API key configured (or direct API keys for models)
- Council orchestration code (will be in `backend/mastermind/council/`)

## Usage
```bash
/test-council
```

You'll be prompted for:
- Test query (e.g., "Explain AI readiness assessment")
- Tier level to test (1, 2, or 3)
- Deliverable type (for chairman selection)

## What This Skill Does

1. **Tier 1 (Single Model Draft)**:
   - Sends query to selected model
   - Shows model response
   - Displays token count and cost

2. **Tier 2 (Review by 2 Models)**:
   - Sends draft to 2 review models
   - Shows critiques from each
   - Displays combined cost

3. **Tier 3 (Chairman Synthesis)**:
   - Selects chairman based on deliverable type:
     - Strategy → Opus 4.5
     - Technical → GPT 5.2
     - Rapid analysis → Gemini 3 Pro
   - Shows final synthesized output
   - Displays total cost across all models

4. **Outputs Results**:
   - Formatted results to console
   - Saves to `test_outputs/council_test_{timestamp}.json`
   - Shows cost breakdown

## Example Output

```
=== TIER 1: DRAFT ===
Model: claude-opus-4.5
Tokens: 512
Cost: $0.015
Response: [draft output]

=== TIER 2: REVIEW ===
Reviewer 1 (gpt-5.2): [critique]
Reviewer 2 (gemini-3-pro): [critique]
Total cost so far: $0.045

=== TIER 3: SYNTHESIS ===
Chairman: claude-opus-4.5 (Strategy deliverable)
Final output: [synthesized response]
Total cost: $0.075
```

## Implementation

**Until backend API exists**, this skill will:
1. Show mock outputs demonstrating the tiered approach
2. Explain what each tier would do
3. Display example cost calculations
4. Provide guidance on implementing the actual council endpoint

**Once `/api/council/invoke` exists**, make actual API calls and show real results.
