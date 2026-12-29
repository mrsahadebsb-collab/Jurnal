"""
Pydantic schemas for User model.
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    
    email: str = Field(..., min_length=1, max_length=255, description="User email")
    password: str = Field(..., min_length=8, description="Password minimum 8 characters")
    full_name: Optional[str] = Field(None, max_length=255, description="Full name")
    time_zone: str = Field("Asia/Kolkata", description="Time zone")
    currency: str = Field("INR", description="Currency code")


class UserLogin(BaseModel):
    """Schema for user login."""
    
    email: str = Field(..., min_length=1, max_length=255, description="User email")
    password: str = Field(..., min_length=8, description="User password")


class Token(BaseModel):
    """Schema for authentication token."""
    
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    
    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    """Schema for user response."""
    
    uuid: str
    email: str
    full_name: Optional[str]
    time_zone: str
    currency: str
    is_active: bool
    email_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserSummary(BaseModel):
    """Schema for user summary."""
    
    uuid: str
    email: str
    full_name: Optional[str]
    is_active: bool
    
    class Config:
        from_attributes = True