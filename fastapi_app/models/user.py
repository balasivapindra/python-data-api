"""User models for authentication."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, EmailStr, Field


class UserRole(str, Enum):
    """User authorization roles."""
    VIEWER = "viewer"
    TRADER = "trader"
    ADMIN = "admin"


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    role: UserRole = UserRole.VIEWER


class User(BaseModel):
    """Complete user representation."""
    id: int
    username: str
    email: str
    role: UserRole
    is_active: bool = True
    created_at: datetime
    last_login: datetime | None = None

    model_config = {"from_attributes": True}


class TokenPayload(BaseModel):
    """JWT token payload."""
    sub: str
    role: UserRole
    exp: datetime
