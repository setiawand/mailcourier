from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from enum import Enum

class ListType(str, Enum):
    private = "private"
    public = "public"

class ListOptin(str, Enum):
    single = "single"
    double = "double"

# Shared properties
class MailingListBase(BaseModel):
    name: Optional[str] = None
    type: Optional[ListType] = ListType.private
    optin: Optional[ListOptin] = ListOptin.single
    tags: Optional[List[str]] = []
    description: Optional[str] = None

# Properties to receive via API on creation
class MailingListCreate(MailingListBase):
    name: str

# Properties to receive via API on update
class MailingListUpdate(MailingListBase):
    pass

class MailingListInDBBase(MailingListBase):
    id: Optional[int] = None
    uuid: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    subscriber_count: Optional[int] = 0

    class Config:
        from_attributes = True

# Additional properties to return via API
class MailingList(MailingListInDBBase):
    pass

# Additional properties stored in DB
class MailingListInDB(MailingListInDBBase):
    pass