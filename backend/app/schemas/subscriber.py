from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, EmailStr
from enum import Enum

class SubscriberStatus(str, Enum):
    enabled = "enabled"
    disabled = "disabled"
    blocklisted = "blocklisted"

# Shared properties
class SubscriberBase(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    status: Optional[SubscriberStatus] = SubscriberStatus.enabled
    attribs: Optional[Dict[str, Any]] = {}

# Properties to receive via API on creation
class SubscriberCreate(SubscriberBase):
    email: EmailStr
    list_ids: Optional[List[int]] = []

# Properties to receive via API on update
class SubscriberUpdate(SubscriberBase):
    list_ids: Optional[List[int]] = None

class SubscriberInDBBase(SubscriberBase):
    id: Optional[int] = None
    uuid: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Additional properties to return via API
class Subscriber(SubscriberInDBBase):
    pass

# Additional properties stored in DB
class SubscriberInDB(SubscriberInDBBase):
    pass