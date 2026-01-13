"""Base repository pattern for Supabase operations."""

from typing import Any, Generic, Optional, Type, TypeVar
from uuid import UUID

from pydantic import BaseModel

from .client import get_supabase_client

T = TypeVar("T", bound=BaseModel)
CreateT = TypeVar("CreateT", bound=BaseModel)
UpdateT = TypeVar("UpdateT", bound=BaseModel)


class BaseRepository(Generic[T, CreateT, UpdateT]):
    """Base repository with CRUD operations."""

    def __init__(self, table_name: str, model_class: Type[T]):
        self.table_name = table_name
        self.model_class = model_class
        self._client = None

    @property
    def client(self):
        """Lazy load Supabase client."""
        if self._client is None:
            self._client = get_supabase_client()
        return self._client

    @property
    def table(self):
        """Get table reference."""
        return self.client.table(self.table_name)

    def get_by_id(self, id: UUID) -> Optional[T]:
        """Get a record by ID."""
        result = self.table.select("*").eq("id", str(id)).execute()
        if result.data:
            return self.model_class(**result.data[0])
        return None

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "created_at",
        ascending: bool = False,
    ) -> list[T]:
        """Get all records with pagination."""
        query = self.table.select("*").order(order_by, desc=not ascending)
        query = query.range(offset, offset + limit - 1)
        result = query.execute()
        return [self.model_class(**row) for row in result.data]

    def create(self, data: CreateT) -> T:
        """Create a new record."""
        # Convert to dict, excluding None values
        insert_data = data.model_dump(exclude_none=True, mode="json")
        result = self.table.insert(insert_data).execute()
        return self.model_class(**result.data[0])

    def update(self, id: UUID, data: UpdateT) -> Optional[T]:
        """Update a record by ID."""
        # Only include non-None values
        update_data = data.model_dump(exclude_none=True, mode="json")
        if not update_data:
            return self.get_by_id(id)

        result = self.table.update(update_data).eq("id", str(id)).execute()
        if result.data:
            return self.model_class(**result.data[0])
        return None

    def delete(self, id: UUID) -> bool:
        """Delete a record by ID."""
        result = self.table.delete().eq("id", str(id)).execute()
        return len(result.data) > 0

    def find_by(self, **filters: Any) -> list[T]:
        """Find records by field values."""
        query = self.table.select("*")
        for field, value in filters.items():
            if value is not None:
                query = query.eq(field, str(value) if isinstance(value, UUID) else value)
        result = query.execute()
        return [self.model_class(**row) for row in result.data]

    def find_one_by(self, **filters: Any) -> Optional[T]:
        """Find a single record by field values."""
        results = self.find_by(**filters)
        return results[0] if results else None

    def count(self, **filters: Any) -> int:
        """Count records matching filters."""
        query = self.table.select("id", count="exact")
        for field, value in filters.items():
            if value is not None:
                query = query.eq(field, str(value) if isinstance(value, UUID) else value)
        result = query.execute()
        return result.count or 0


# ============== Concrete Repositories ==============

from .models import (
    Organization, OrganizationCreate, OrganizationUpdate,
    User, UserCreate, UserUpdate,
    Engagement, EngagementCreate, EngagementUpdate,
    Phase, PhaseCreate, PhaseUpdate,
    Deliverable, DeliverableCreate, DeliverableUpdate,
    AIRun, AIRunCreate, AIRunUpdate,
    Document, DocumentCreate, DocumentUpdate,
)


class OrganizationRepository(BaseRepository[Organization, OrganizationCreate, OrganizationUpdate]):
    """Repository for organizations."""

    def __init__(self):
        super().__init__("organizations", Organization)


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """Repository for users."""

    def __init__(self):
        super().__init__("users", User)

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.find_one_by(email=email)


class EngagementRepository(BaseRepository[Engagement, EngagementCreate, EngagementUpdate]):
    """Repository for engagements."""

    def __init__(self):
        super().__init__("engagements", Engagement)

    def get_by_organization(self, organization_id: UUID) -> list[Engagement]:
        """Get all engagements for an organization."""
        return self.find_by(organization_id=organization_id)

    def get_active(self) -> list[Engagement]:
        """Get all active engagements."""
        return self.find_by(status="active")


class PhaseRepository(BaseRepository[Phase, PhaseCreate, PhaseUpdate]):
    """Repository for phases."""

    def __init__(self):
        super().__init__("phases", Phase)

    def get_by_engagement(self, engagement_id: UUID) -> list[Phase]:
        """Get all phases for an engagement."""
        return self.find_by(engagement_id=engagement_id)


class DeliverableRepository(BaseRepository[Deliverable, DeliverableCreate, DeliverableUpdate]):
    """Repository for deliverables."""

    def __init__(self):
        super().__init__("deliverables", Deliverable)

    def get_by_phase(self, phase_id: UUID) -> list[Deliverable]:
        """Get all deliverables for a phase."""
        return self.find_by(phase_id=phase_id)

    def get_by_engagement(self, engagement_id: UUID) -> list[Deliverable]:
        """Get all deliverables for an engagement."""
        return self.find_by(engagement_id=engagement_id)


class AIRunRepository(BaseRepository[AIRun, AIRunCreate, AIRunUpdate]):
    """Repository for AI runs."""

    def __init__(self):
        super().__init__("ai_runs", AIRun)

    def get_by_engagement(self, engagement_id: UUID) -> list[AIRun]:
        """Get all AI runs for an engagement."""
        return self.find_by(engagement_id=engagement_id)

    def get_by_deliverable(self, deliverable_id: UUID) -> list[AIRun]:
        """Get all AI runs for a deliverable."""
        return self.find_by(deliverable_id=deliverable_id)


class DocumentRepository(BaseRepository[Document, DocumentCreate, DocumentUpdate]):
    """Repository for documents."""

    def __init__(self):
        super().__init__("documents", Document)

    def get_by_engagement(self, engagement_id: UUID) -> list[Document]:
        """Get all documents for an engagement."""
        return self.find_by(engagement_id=engagement_id)

    def get_examples(self, deliverable_type: Optional[str] = None) -> list[Document]:
        """Get example documents, optionally filtered by deliverable type."""
        if deliverable_type:
            return self.find_by(source_type="example", deliverable_type=deliverable_type)
        return self.find_by(source_type="example")
