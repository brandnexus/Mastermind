"""Deliverable API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from mastermind.db import DeliverableRepository, PhaseRepository
from mastermind.db.models import Deliverable, DeliverableCreate, DeliverableUpdate

router = APIRouter(prefix="/api/deliverables", tags=["deliverables"])

deliverable_repo = DeliverableRepository()
phase_repo = PhaseRepository()


@router.get("", response_model=list[Deliverable])
async def list_deliverables(
    engagement_id: UUID | None = None,
    phase_id: UUID | None = None,
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    """List deliverables with optional filters."""
    if phase_id:
        return deliverable_repo.get_by_phase(phase_id)
    if engagement_id:
        return deliverable_repo.get_by_engagement(engagement_id)
    if status:
        return deliverable_repo.find_by(status=status)
    return deliverable_repo.get_all(limit=limit, offset=offset)


@router.get("/{deliverable_id}", response_model=Deliverable)
async def get_deliverable(deliverable_id: UUID):
    """Get a deliverable by ID."""
    deliverable = deliverable_repo.get_by_id(deliverable_id)
    if not deliverable:
        raise HTTPException(status_code=404, detail="Deliverable not found")
    return deliverable


@router.post("", response_model=Deliverable, status_code=201)
async def create_deliverable(data: DeliverableCreate):
    """Create a new deliverable."""
    # Verify phase exists
    phase = phase_repo.get_by_id(data.phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    return deliverable_repo.create(data)


@router.patch("/{deliverable_id}", response_model=Deliverable)
async def update_deliverable(deliverable_id: UUID, data: DeliverableUpdate):
    """Update a deliverable."""
    deliverable = deliverable_repo.update(deliverable_id, data)
    if not deliverable:
        raise HTTPException(status_code=404, detail="Deliverable not found")
    return deliverable


@router.delete("/{deliverable_id}", status_code=204)
async def delete_deliverable(deliverable_id: UUID):
    """Delete a deliverable."""
    deleted = deliverable_repo.delete(deliverable_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Deliverable not found")
