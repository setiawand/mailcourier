from pydantic import BaseModel, Field, validator
from typing import Optional, List as PyList
from datetime import datetime
from uuid import UUID


class ListBase(BaseModel):
    """Base list schema"""
    name: str = Field(..., min_length=1, max_length=255)
    type: str = Field(default="public", regex="^(public|private)$")
    optin: str = Field(default="single", regex="^(single|double)$")
    tags: Optional[str] = None
    description: Optional[str] = None


class ListCreate(ListBase):
    """Schema for creating a list"""
    pass


class ListUpdate(BaseModel):
    """Schema for updating a list"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[str] = Field(None, regex="^(public|private)$")
    optin: Optional[str] = Field(None, regex="^(single|double)$")
    tags: Optional[str] = None
    description: Optional[str] = None


class ListInDB(ListBase):
    """Schema for list in database"""
    id: int
    uuid: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ListSimple(ListInDB):
    """Simple list schema for references"""
    subscriber_count: int = 0
    
    class Config:
        from_attributes = True


class List(ListInDB):
    """Schema for list response"""
    subscriber_count: int = 0
    tag_list: PyList[str] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class ListWithSubscribers(List):
    """Schema for list with subscribers"""
    subscribers: PyList['SubscriberSimple'] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class ListStats(BaseModel):
    """Schema for list statistics"""
    total_lists: int
    total_subscribers: int
    avg_subscribers_per_list: float
    most_popular_list: Optional[str] = None


class SubscriberSimple(BaseModel):
    """Simple subscriber schema for references"""
    id: int
    email: str
    name: Optional[str] = None
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Forward reference resolution
ListWithSubscribers.model_rebuild()