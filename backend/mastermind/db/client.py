"""Supabase client configuration."""

from functools import lru_cache

from supabase import Client, create_client

from mastermind.config import get_settings


@lru_cache
def get_supabase_client() -> Client:
    """Get cached Supabase client instance."""
    settings = get_settings()
    return create_client(
        settings.supabase_url,
        settings.supabase_service_key,
    )


# Convenience alias
supabase = get_supabase_client
