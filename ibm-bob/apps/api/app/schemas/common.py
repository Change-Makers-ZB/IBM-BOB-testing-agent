"""
Common Pydantic schemas shared across the API.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ErrorResponse(BaseSchema):
    """Standard error response shape."""

    error: str
    message: str


class HealthResponse(BaseSchema):
    """Health check response."""

    status: str
    version: str
    environment: str


class ReadyResponse(BaseSchema):
    """Readiness check response."""

    status: str
    database: str
    checks: dict[str, str]


class PaginatedResponse(BaseSchema, Generic[T]):
    """Generic paginated response wrapper."""

    items: list[T]
    total: int
    page: int
    page_size: int
    has_next: bool
