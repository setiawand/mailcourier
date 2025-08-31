from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List as PyList
from datetime import datetime
from uuid import UUID


class CampaignBase(BaseModel):
    """Base campaign schema"""
    name: str = Field(..., min_length=1, max_length=255)
    subject: str = Field(..., min_length=1, max_length=500)
    from_email: EmailStr
    from_name: Optional[str] = None
    reply_to: Optional[EmailStr] = None
    body: str = Field(..., min_length=1)
    alt_body: Optional[str] = None
    type: str = Field(default="regular", regex="^(regular|optin)$")
    content_type: str = Field(default="richtext", regex="^(richtext|html|markdown|plain)$")
    template_id: Optional[int] = None
    send_at: Optional[datetime] = None


class CampaignCreate(CampaignBase):
    """Schema for creating a campaign"""
    lists: PyList[int] = Field(..., min_items=1, description="List IDs to send campaign to")
    
    @validator('lists')
    def validate_lists_not_empty(cls, v):
        if not v:
            raise ValueError('At least one list must be selected')
        return v


class CampaignUpdate(BaseModel):
    """Schema for updating a campaign"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    subject: Optional[str] = Field(None, min_length=1, max_length=500)
    from_email: Optional[EmailStr] = None
    from_name: Optional[str] = None
    reply_to: Optional[EmailStr] = None
    body: Optional[str] = Field(None, min_length=1)
    alt_body: Optional[str] = None
    type: Optional[str] = Field(None, regex="^(regular|optin)$")
    content_type: Optional[str] = Field(None, regex="^(richtext|html|markdown|plain)$")
    template_id: Optional[int] = None
    send_at: Optional[datetime] = None
    lists: Optional[PyList[int]] = None


class CampaignInDB(CampaignBase):
    """Schema for campaign in database"""
    id: int
    uuid: UUID
    status: str
    to_send: int = 0
    sent: int = 0
    max_subscriber_id: int = 0
    last_subscriber_id: int = 0
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class Campaign(CampaignInDB):
    """Schema for campaign response"""
    open_rate: float = 0.0
    total_views: int = 0
    unique_views: int = 0
    
    class Config:
        from_attributes = True


class CampaignWithLists(Campaign):
    """Schema for campaign with associated lists"""
    lists: PyList['ListSimple'] = Field(default_factory=list)
    template: Optional['TemplateSimple'] = None
    created_by_user: Optional['UserSimple'] = None
    
    class Config:
        from_attributes = True


class CampaignStats(BaseModel):
    """Schema for campaign statistics"""
    total_campaigns: int
    draft: int
    scheduled: int
    running: int
    finished: int
    cancelled: int
    total_sent: int
    avg_open_rate: float


class CampaignAction(BaseModel):
    """Schema for campaign actions"""
    action: str = Field(..., regex="^(start|pause|cancel|test)$")
    test_email: Optional[EmailStr] = None
    
    @validator('test_email')
    def validate_test_email_for_test_action(cls, v, values):
        if values.get('action') == 'test' and not v:
            raise ValueError('Test email is required for test action')
        return v


# Simple schemas for references
class ListSimple(BaseModel):
    id: int
    name: str
    type: str
    subscriber_count: int = 0
    
    class Config:
        from_attributes = True


class TemplateSimple(BaseModel):
    id: int
    name: str
    type: str
    
    class Config:
        from_attributes = True


class UserSimple(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# Forward reference resolution
CampaignWithLists.model_rebuild()