"""
Base model with common fields
"""

from sqlalchemy import Column, DateTime, func, String
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from uuid import uuid4
from datetime import datetime


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps"""
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)


class UUIDMixin:
    """Mixin that adds UUID primary key"""
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
