from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from enum import Enum

class CampaignStatus(str, Enum):
    draft = "draft"
    scheduled = "scheduled"
    running = "running"
    paused = "paused"
    finished = "finished"
    cancelled = "cancelled"

class CampaignType(str, Enum):
    regular = "regular"
    optin = "optin"

# Shared properties
class CampaignBase(BaseModel):
    name: Optional[str] = None
    subject: Optional[str] = None
    from_email: Optional[str] = None
    body: Optional[str] = None
    content_type: Optional[str] = "richtext"
    status: Optional[CampaignStatus] = CampaignStatus.draft
    type: Optional[CampaignType] = CampaignType.regular
    tags: Optional[List[str]] = []
    template_id: Optional[int] = None
    messenger: Optional[str] = "email"

# Properties to receive via API on creation
class CampaignCreate(CampaignBase):
    name: str
    subject: str
    from_email: str
    body: str
    list_ids: List[int]

# Properties to receive via API on update
class CampaignUpdate(CampaignBase):
    list_ids: Optional[List[int]] = None

class CampaignInDBBase(CampaignBase):
    id: Optional[int] = None
    uuid: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    to_send: Optional[int] = 0
    sent: Optional[int] = 0
    max_subscriber_id: Optional[int] = 0
    last_subscriber_id: Optional[int] = 0

    class Config:
        from_attributes = True

# Additional properties to return via API
class Campaign(CampaignInDBBase):
    pass

# Additional properties stored in DB
class CampaignInDB(CampaignInDBBase):
    pass