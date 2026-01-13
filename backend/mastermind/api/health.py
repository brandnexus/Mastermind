"""Health check endpoint."""

from fastapi import APIRouter, HTTPException

from mastermind.config import get_settings
from mastermind.db import get_supabase_client

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """Check API and database health."""
    settings = get_settings()

    # Test Supabase connection
    db_status = "ok"
    db_error = None
    try:
        client = get_supabase_client()
        # Simple query to verify connection
        result = client.table("organizations").select("id").limit(1).execute()
        db_status = "connected"
    except Exception as e:
        db_status = "error"
        db_error = str(e)

    return {
        "status": "ok",
        "version": "0.1.0",
        "environment": settings.env,
        "database": {
            "status": db_status,
            "error": db_error,
        },
    }


@router.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Mastermind API",
        "version": "0.1.0",
        "docs": "/docs",
    }
