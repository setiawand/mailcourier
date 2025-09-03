from typing import Optional
from datetime import datetime
from pydantic import BaseModel
from enum import Enum

class TemplateType(str, Enum):
    campaign = "campaign"
    tx = "tx"

# Shared properties
class TemplateBase(BaseModel):
    name: Optional[str] = None
    type: Optional[TemplateType] = TemplateType.campaign
    subject: Optional[str] = None
    body: Optional[str] = None
    is_default: Optional[bool] = False

# Properties to receive via API on creation
class TemplateCreate(TemplateBase):
    name: str
    body: str

# Properties to receive via API on update
class TemplateUpdate(TemplateBase):
    pass

class TemplateInDBBase(TemplateBase):
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Additional properties to return via API
class Template(TemplateInDBBase):
    pass

# Additional properties stored in DB
class TemplateInDB(TemplateInDBBase):
    pass