"""Pydantic models for database entities."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ============== Base Models ==============

class TimestampMixin(BaseModel):
    """Mixin for timestamp fields."""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# ============== Organizations ==============

class OrganizationBase(BaseModel):
    """Base organization fields."""
    name: str
    industry: Optional[str] = None
    company_size: Optional[str] = None  # 'startup', 'smb', 'mid-market', 'enterprise'
    website: Optional[str] = None
    logo_url: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class OrganizationCreate(OrganizationBase):
    """Fields for creating an organization."""
    pass


class OrganizationUpdate(BaseModel):
    """Fields for updating an organization."""
    name: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class Organization(OrganizationBase, TimestampMixin):
    """Full organization model."""
    id: UUID


# ============== Users ==============

class UserBase(BaseModel):
    """Base user fields."""
    email: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    organization_id: Optional[UUID] = None
    role: str = "viewer"  # 'admin', 'consultant', 'client', 'viewer'
    preferences: dict[str, Any] = Field(default_factory=dict)


class UserCreate(UserBase):
    """Fields for creating a user."""
    id: UUID  # Must match auth.users id


class UserUpdate(BaseModel):
    """Fields for updating a user."""
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    organization_id: Optional[UUID] = None
    role: Optional[str] = None
    preferences: Optional[dict[str, Any]] = None


class User(UserBase, TimestampMixin):
    """Full user model."""
    id: UUID


# ============== Engagements ==============

class EngagementBase(BaseModel):
    """Base engagement fields."""
    organization_id: UUID
    name: str
    description: Optional[str] = None
    status: str = "draft"  # 'draft', 'active', 'paused', 'completed', 'archived'
    start_date: Optional[date] = None
    target_end_date: Optional[date] = None
    current_phase: str = "ignite"  # 'ignite', 'navigate', 'architect', 'accelerate', 'codify'
    lead_consultant_id: Optional[UUID] = None
    gdrive_folder_id: Optional[str] = None
    gdrive_folder_url: Optional[str] = None
    config: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EngagementCreate(EngagementBase):
    """Fields for creating an engagement."""
    pass


class EngagementUpdate(BaseModel):
    """Fields for updating an engagement."""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    target_end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    current_phase: Optional[str] = None
    lead_consultant_id: Optional[UUID] = None
    gdrive_folder_id: Optional[str] = None
    gdrive_folder_url: Optional[str] = None
    config: Optional[dict[str, Any]] = None
    metadata: Optional[dict[str, Any]] = None


class Engagement(EngagementBase, TimestampMixin):
    """Full engagement model."""
    id: UUID
    actual_end_date: Optional[date] = None
    total_cost: Decimal = Decimal("0")
    total_ai_runs: int = 0


# ============== Phases ==============

class PhaseBase(BaseModel):
    """Base phase fields."""
    engagement_id: UUID
    phase_type: str  # 'ignite', 'navigate', 'architect', 'accelerate', 'codify'
    status: str = "pending"  # 'pending', 'in_progress', 'review', 'approved', 'completed'
    gdrive_inputs_folder_id: Optional[str] = None
    gdrive_outputs_folder_id: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class PhaseCreate(PhaseBase):
    """Fields for creating a phase."""
    pass


class PhaseUpdate(BaseModel):
    """Fields for updating a phase."""
    status: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    approval_notes: Optional[str] = None
    gdrive_inputs_folder_id: Optional[str] = None
    gdrive_outputs_folder_id: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class Phase(PhaseBase, TimestampMixin):
    """Full phase model."""
    id: UUID
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    approval_notes: Optional[str] = None
    total_cost: Decimal = Decimal("0")
    total_ai_runs: int = 0


# ============== Deliverables ==============

class DeliverableBase(BaseModel):
    """Base deliverable fields."""
    phase_id: UUID
    engagement_id: UUID
    deliverable_type: str
    title: str
    description: Optional[str] = None
    status: str = "draft"  # 'draft', 'generating', 'review', 'approved', 'final'
    content: Optional[dict[str, Any]] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class DeliverableCreate(DeliverableBase):
    """Fields for creating a deliverable."""
    pass


class DeliverableUpdate(BaseModel):
    """Fields for updating a deliverable."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    content: Optional[dict[str, Any]] = None
    pdf_storage_path: Optional[str] = None
    pptx_storage_path: Optional[str] = None
    artifact_url: Optional[str] = None
    gdrive_file_id: Optional[str] = None
    gdrive_file_url: Optional[str] = None
    quality_score: Optional[Decimal] = None
    feedback: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class Deliverable(DeliverableBase, TimestampMixin):
    """Full deliverable model."""
    id: UUID
    pdf_storage_path: Optional[str] = None
    pptx_storage_path: Optional[str] = None
    artifact_url: Optional[str] = None
    gdrive_file_id: Optional[str] = None
    gdrive_file_url: Optional[str] = None
    version: int = 1
    quality_score: Optional[Decimal] = None
    feedback: Optional[str] = None
    generated_by_run_id: Optional[UUID] = None
    generation_cost: Optional[Decimal] = None


# ============== AI Runs ==============

class AIRunBase(BaseModel):
    """Base AI run fields."""
    engagement_id: Optional[UUID] = None
    phase_id: Optional[UUID] = None
    deliverable_id: Optional[UUID] = None
    run_type: str  # 'council_full', 'council_tier1', etc.
    models_used: list[str]
    chairman_model: Optional[str] = None
    prompt_version_id: Optional[UUID] = None
    system_prompt: Optional[str] = None
    user_prompt: Optional[str] = None
    input_context: Optional[dict[str, Any]] = None


class AIRunCreate(AIRunBase):
    """Fields for creating an AI run."""
    pass


class AIRunUpdate(BaseModel):
    """Fields for updating an AI run."""
    raw_outputs: Optional[dict[str, Any]] = None
    final_output: Optional[str] = None
    total_input_tokens: Optional[int] = None
    total_output_tokens: Optional[int] = None
    total_cost: Optional[Decimal] = None
    latency_ms: Optional[int] = None
    quality_score: Optional[Decimal] = None
    quality_feedback: Optional[str] = None
    status: Optional[str] = None
    error_message: Optional[str] = None
    completed_at: Optional[datetime] = None


class AIRun(AIRunBase):
    """Full AI run model."""
    id: UUID
    raw_outputs: Optional[dict[str, Any]] = None
    final_output: Optional[str] = None
    total_input_tokens: Optional[int] = None
    total_output_tokens: Optional[int] = None
    total_cost: Optional[Decimal] = None
    latency_ms: Optional[int] = None
    quality_score: Optional[Decimal] = None
    quality_feedback: Optional[str] = None
    status: str = "pending"
    error_message: Optional[str] = None
    trace_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


# ============== Documents ==============

class DocumentBase(BaseModel):
    """Base document fields."""
    source_type: str  # 'client_upload', 'template', 'example', 'instruction'
    filename: str
    file_type: Optional[str] = None
    engagement_id: Optional[UUID] = None
    phase: Optional[str] = None
    deliverable_type: Optional[str] = None
    quality_weight: Decimal = Decimal("1.0")
    title: Optional[str] = None
    description: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    industry: Optional[str] = None
    company_size: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class DocumentCreate(DocumentBase):
    """Fields for creating a document."""
    gdrive_file_id: Optional[str] = None
    gdrive_folder_id: Optional[str] = None
    storage_path: Optional[str] = None
    file_size_bytes: Optional[int] = None


class DocumentUpdate(BaseModel):
    """Fields for updating a document."""
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[list[str]] = None
    quality_weight: Optional[Decimal] = None
    processing_status: Optional[str] = None
    chunk_count: Optional[int] = None
    metadata: Optional[dict[str, Any]] = None


class Document(DocumentBase, TimestampMixin):
    """Full document model."""
    id: UUID
    gdrive_file_id: Optional[str] = None
    gdrive_folder_id: Optional[str] = None
    storage_path: Optional[str] = None
    file_size_bytes: Optional[int] = None
    processing_status: str = "pending"
    chunk_count: Optional[int] = None
