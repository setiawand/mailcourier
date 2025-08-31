from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class TemplateBase(BaseModel):
    """Base template schema"""
    name: str = Field(..., min_length=1, max_length=255)
    subject: Optional[str] = Field(None, max_length=500)
    body: str = Field(..., min_length=1)
    type: str = Field(default="campaign", regex="^(campaign|tx)$")
    is_default: bool = False


class TemplateCreate(TemplateBase):
    """Schema for creating a template"""
    pass


class TemplateUpdate(BaseModel):
    """Schema for updating a template"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    subject: Optional[str] = Field(None, max_length=500)
    body: Optional[str] = Field(None, min_length=1)
    type: Optional[str] = Field(None, regex="^(campaign|tx)$")
    is_default: Optional[bool] = None


class TemplateInDB(TemplateBase):
    """Schema for template in database"""
    id: int
    uuid: UUID
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Template(TemplateInDB):
    """Schema for template response"""
    created_by_user: Optional['UserSimple'] = None
    
    class Config:
        from_attributes = True


class TemplateRender(BaseModel):
    """Schema for template rendering"""
    context: Dict[str, Any] = Field(default_factory=dict)


class TemplateRendered(BaseModel):
    """Schema for rendered template"""
    subject: str
    body: str


class TemplatePreview(BaseModel):
    """Schema for template preview"""
    template_id: int
    context: Dict[str, Any] = Field(default_factory=dict)
    subscriber_id: Optional[int] = None


class TemplateStats(BaseModel):
    """Schema for template statistics"""
    total_templates: int
    campaign_templates: int
    transactional_templates: int
    default_templates: int
    most_used_template: Optional[str] = None


# Simple schema for references
class UserSimple(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# Forward reference resolution
Template.model_rebuild()