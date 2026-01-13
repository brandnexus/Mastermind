---
name: validate-deliverable
description: Validate generated deliverables against quality standards and templates
tags: [validation, quality, deliverables]
version: 1.0.0
---

# Validate Deliverable

## Overview
This skill validates a generated deliverable (JSON content model, PDF, or PPTX) against the expected schema, template requirements, and quality standards defined in `docs/SUBAGENTS.md`.

## Prerequisites
- Deliverable file to validate
- Schema definitions in `docs/SUBAGENTS.md`
- Templates in `knowledge/templates/`

## Usage
```bash
/validate-deliverable
```

You'll be prompted for:
- Deliverable type (e.g., "AI Readiness Assessment", "State of Play", "Use Case Portfolio")
- File path to validate
- Validation strictness (strict/normal/lenient)

## What This Skill Does

1. **Schema Validation**:
   - Checks JSON structure against expected schema
   - Validates required fields present
   - Checks data types correct
   - Ensures no missing sections

2. **Content Quality Checks**:
   - Detects placeholder text ("TODO", "Lorem ipsum", "[INSERT]")
   - Checks for incomplete sections
   - Validates minimum content length per section
   - Ensures executive summary present
   - Checks for proper headings/structure

3. **Template Compliance**:
   - Compares against template structure
   - Validates section order
   - Checks for required subsections
   - Ensures consistent formatting

4. **Deliverable-Specific Rules**:
   - **AI Readiness Assessment**: Validates 5 dimensions, scoring present, recommendations included
   - **State of Play**: Checks landscape analysis, competitive benchmarks, opportunity identification
   - **Use Case Portfolio**: Validates Impact/Effort scoring, prioritization matrix, documentation completeness
   - **POC Roadmap**: Ensures milestones, success metrics, resource allocation present

5. **Generates Validation Report**:
   - Lists all issues found (errors vs warnings)
   - Provides specific line/section references
   - Suggests fixes for common issues
   - Assigns overall quality score

## Example Output

```
=== DELIVERABLE VALIDATION ===

Deliverable: AI Readiness Assessment
File: outputs/readiness_assessment_acme.json
Type: JSON content model

Schema Validation: ✓ PASS
- All required fields present
- Data types correct
- Structure matches schema

Content Quality Checks:
✓ Executive summary present (342 words)
✓ All 5 dimensions covered
⚠️ WARNING: Section 3.2 may contain placeholder text ("TBD")
✓ Recommendations section complete (8 recommendations)
✗ ERROR: Scoring matrix incomplete (missing 2 dimensions)

Template Compliance: ⚠️ PARTIAL
✓ Section order correct
✓ All required subsections present
⚠️ WARNING: Formatting inconsistency in dimension headings

Deliverable-Specific Rules (AI Readiness):
✓ 5 dimensions present
✗ ERROR: Dimension 4 (Data Maturity) missing score
✓ Overall readiness score calculated
✓ Prioritized recommendations included

=== SUMMARY ===
Errors: 2
Warnings: 2
Quality Score: 75/100

Issues to fix:
1. [ERROR] Complete scoring matrix for all 5 dimensions
2. [ERROR] Add score for Data Maturity dimension
3. [WARNING] Replace "TBD" placeholder in section 3.2
4. [WARNING] Standardize heading format for dimension titles

Validation report saved to: validation_reports/readiness_assessment_acme_20250106.txt
```

## Implementation

**Until backend API exists**, this skill will:
1. Read the deliverable file (JSON, PDF text, or PPTX outline)
2. Parse and check against schemas from `docs/SUBAGENTS.md`
3. Run content quality checks locally
4. Generate validation report
5. Provide guidance on fixing issues

**Once `/api/deliverables/validate` exists**, can also:
- Call API endpoint for server-side validation
- Compare local vs server validation results
- Leverage more sophisticated content analysis
