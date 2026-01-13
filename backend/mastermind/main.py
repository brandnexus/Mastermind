"""FastAPI application entry point."""

import structlog
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from mastermind.config import get_settings
from mastermind.api import (
    health_router,
    organizations_router,
    engagements_router,
    deliverables_router,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logger = structlog.get_logger()

settings = get_settings()

app = FastAPI(
    title="Mastermind API",
    description="AI-powered consulting automation platform",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://*.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(organizations_router)
app.include_router(engagements_router)
app.include_router(deliverables_router)


@app.on_event("startup")
async def startup_event():
    """Application startup tasks."""
    logger.info("Starting Mastermind API", env=settings.env)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks."""
    logger.info("Shutting down Mastermind API")


if __name__ == "__main__":
    uvicorn.run(
        "mastermind.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
    )
