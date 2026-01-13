---
name: create-migration
description: Generate a new Supabase/Alembic database migration file
tags: [database, migration, supabase]
version: 1.0.0
---

# Create Migration

## Overview
This skill generates a properly formatted Alembic migration file for the Mastermind database schema, using the specifications from `docs/DATA_MODEL.md`.

## Prerequisites
- Backend structure initialized
- Alembic configured in `backend/`
- `docs/DATA_MODEL.md` exists with schema definitions

## Usage
```bash
/create-migration
```

You'll be prompted for:
- Migration description (e.g., "create organizations table")
- Which tables/features to include (if creating from DATA_MODEL.md)

## What This Skill Does

1. **Prompts for Migration Details**:
   - Asks for a descriptive name
   - Optionally asks which tables from DATA_MODEL.md to include

2. **Generates Migration File**:
   - Creates timestamped file in `backend/mastermind/db/migrations/versions/`
   - Includes proper `upgrade()` and `downgrade()` functions
   - Adds table definitions with columns, constraints, indexes
   - Includes RLS (Row Level Security) policies if applicable
   - Adds pgvector-specific operations if needed

3. **Validates Migration**:
   - Checks SQL syntax
   - Ensures downgrade properly reverses upgrade
   - Warns about potential data loss operations

## Example Output

For "create organizations table":
```sql
def upgrade() -> None:
    op.create_table(
        'organizations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        # ... more columns
        sa.PrimaryKeyConstraint('id')
    )
    # Add RLS policies
    op.execute("ALTER TABLE organizations ENABLE ROW LEVEL SECURITY")

def downgrade() -> None:
    op.drop_table('organizations')
```

## Implementation

Read `docs/DATA_MODEL.md`, parse table definitions, and generate Alembic-compatible migration code. Include RLS policies from the schema.

Since backend may not be fully set up yet, show the generated migration content and guidance on where to place it.
