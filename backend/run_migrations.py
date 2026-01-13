"""
Run Supabase migrations.

Since Supabase doesn't expose a raw SQL endpoint via REST API,
this script outputs instructions for running migrations manually
or can be used with psycopg2 if you have the database connection string.

For now, run these migrations in the Supabase SQL Editor:
https://supabase.com/dashboard/project/dkkdwurewvdbazydmezw/sql
"""

from pathlib import Path

MIGRATIONS = [
    "001_extensions.sql",
    "002_core_tables.sql",
    "003_engagements.sql",
    "004_ai_operations.sql",
    "005_knowledge_base.sql",
    "006_functions.sql",
    "007_rls_policies.sql",
]

def main():
    migrations_dir = Path(__file__).parent.parent / "supabase" / "migrations"

    print("=" * 70)
    print("SUPABASE MIGRATIONS - Copy/Paste into SQL Editor")
    print("https://supabase.com/dashboard/project/dkkdwurewvdbazydmezw/sql")
    print("=" * 70)

    all_sql = []

    for migration in MIGRATIONS:
        migration_path = migrations_dir / migration
        if migration_path.exists():
            sql = migration_path.read_text()
            all_sql.append(f"-- ========== {migration} ==========")
            all_sql.append(sql)
            print(f"[OK] Loaded: {migration}")
        else:
            print(f"[MISSING] {migration}")

    # Write combined migration file
    combined_path = migrations_dir / "combined_migration.sql"
    combined_path.write_text("\n\n".join(all_sql))

    print("\n" + "=" * 70)
    print(f"Combined migration written to:")
    print(f"  {combined_path}")
    print("\nCopy the contents and paste into Supabase SQL Editor.")
    print("=" * 70)

if __name__ == "__main__":
    main()
