from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class SubscriberBase(BaseModel):
    """Base subscriber schema"""
    email: EmailStr
    name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    status: str = Field(default="enabled", regex="^(enabled|disabled|blocklisted)$")
    attributes: Dict[str, Any] = Field(default_factory=dict)
    preconfirm_subscriptions: bool = False


class SubscriberCreate(SubscriberBase):
    """Schema for creating a subscriber"""
    lists: Optional[List[int]] = Field(default_factory=list, description="List IDs to subscribe to")
    
    @validator('attributes')
    def validate_attributes(cls, v):
        if not isinstance(v, dict):
            raise ValueError('Attributes must be a dictionary')
        return v


class SubscriberUpdate(BaseModel):
    """Schema for updating a subscriber"""
    name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    status: Optional[str] = Field(None, regex="^(enabled|disabled|blocklisted)$")
    attributes: Optional[Dict[str, Any]] = None
    preconfirm_subscriptions: Optional[bool] = None
    
    @validator('attributes')
    def validate_attributes(cls, v):
        if v is not None and not isinstance(v, dict):
            raise ValueError('Attributes must be a dictionary')
        return v


class SubscriberInDB(SubscriberBase):
    """Schema for subscriber in database"""
    id: int
    uuid: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Subscriber(SubscriberInDB):
    """Schema for subscriber response"""
    full_name: str
    
    class Config:
        from_attributes = True


class SubscriberWithLists(Subscriber):
    """Schema for subscriber with associated lists"""
    lists: List['ListSimple'] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class SubscriberImport(BaseModel):
    """Schema for bulk subscriber import"""
    subscribers: List[SubscriberCreate]
    overwrite: bool = False
    
    @validator('subscribers')
    def validate_subscribers_not_empty(cls, v):
        if not v:
            raise ValueError('Subscribers list cannot be empty')
        return v


class SubscriberStats(BaseModel):
    """Schema for subscriber statistics"""
    total: int
    enabled: int
    disabled: int
    blocklisted: int
    growth_rate: float = 0.0


# Forward reference resolution
from .list import ListSimple
SubscriberWithLists.model_rebuild()