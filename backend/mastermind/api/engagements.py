"""Engagement API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from mastermind.db import EngagementRepository, PhaseRepository
from mastermind.db.models import (
    Engagement, EngagementCreate, EngagementUpdate,
    Phase, PhaseCreate,
)

router = APIRouter(prefix="/api/engagements", tags=["engagements"])

engagement_repo = EngagementRepository()
phase_repo = PhaseRepository()

# Standard phases for AI Accelerator program
STANDARD_PHASES = ["ignite", "navigate", "architect", "accelerate", "codify"]


@router.get("", response_model=list[Engagement])
async def list_engagements(
    organization_id: UUID | None = None,
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    """List engagements with optional filters."""
    if organization_id:
        return engagement_repo.get_by_organization(organization_id)
    if status:
        return engagement_repo.find_by(status=status)
    return engagement_repo.get_all(limit=limit, offset=offset)


@router.get("/{engagement_id}", response_model=Engagement)
async def get_engagement(engagement_id: UUID):
    """Get an engagement by ID."""
    engagement = engagement_repo.get_by_id(engagement_id)
    if not engagement:
        raise HTTPException(status_code=404, detail="Engagement not found")
    return engagement


@router.post("", response_model=Engagement, status_code=201)
async def create_engagement(data: EngagementCreate):
    """Create a new engagement with standard phases."""
    # Create the engagement
    engagement = engagement_repo.create(data)

    # Create standard phases for AI Accelerator
    for phase_type in STANDARD_PHASES:
        phase_repo.create(PhaseCreate(
            engagement_id=engagement.id,
            phase_type=phase_type,
            status="pending",
        ))

    return engagement


@router.patch("/{engagement_id}", response_model=Engagement)
async def update_engagement(engagement_id: UUID, data: EngagementUpdate):
    """Update an engagement."""
    engagement = engagement_repo.update(engagement_id, data)
    if not engagement:
        raise HTTPException(status_code=404, detail="Engagement not found")
    return engagement


@router.delete("/{engagement_id}", status_code=204)
async def delete_engagement(engagement_id: UUID):
    """Delete an engagement and all related data."""
    deleted = engagement_repo.delete(engagement_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Engagement not found")


@router.get("/{engagement_id}/phases", response_model=list[Phase])
async def get_engagement_phases(engagement_id: UUID):
    """Get all phases for an engagement."""
    # Verify engagement exists
    engagement = engagement_repo.get_by_id(engagement_id)
    if not engagement:
        raise HTTPException(status_code=404, detail="Engagement not found")

    return phase_repo.get_by_engagement(engagement_id)
