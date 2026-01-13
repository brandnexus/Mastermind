"""Organization API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from mastermind.db import OrganizationRepository
from mastermind.db.models import Organization, OrganizationCreate, OrganizationUpdate

router = APIRouter(prefix="/api/organizations", tags=["organizations"])

repo = OrganizationRepository()


@router.get("", response_model=list[Organization])
async def list_organizations(limit: int = 100, offset: int = 0):
    """List all organizations."""
    return repo.get_all(limit=limit, offset=offset)


@router.get("/{organization_id}", response_model=Organization)
async def get_organization(organization_id: UUID):
    """Get an organization by ID."""
    org = repo.get_by_id(organization_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.post("", response_model=Organization, status_code=201)
async def create_organization(data: OrganizationCreate):
    """Create a new organization."""
    return repo.create(data)


@router.patch("/{organization_id}", response_model=Organization)
async def update_organization(organization_id: UUID, data: OrganizationUpdate):
    """Update an organization."""
    org = repo.update(organization_id, data)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.delete("/{organization_id}", status_code=204)
async def delete_organization(organization_id: UUID):
    """Delete an organization."""
    deleted = repo.delete(organization_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Organization not found")
