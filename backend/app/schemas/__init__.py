"""Pydantic schemas for API validation and serialization"""

from .user import User, UserCreate, UserUpdate, UserLogin, Token, TokenData
from .subscriber import (
    Subscriber,
    SubscriberCreate,
    SubscriberUpdate,
    SubscriberWithLists,
    SubscriberImport,
    SubscriberStats
)
from .list import (
    List,
    ListCreate,
    ListUpdate,
    ListSimple,
    ListWithSubscribers,
    ListStats
)
from .campaign import (
    Campaign,
    CampaignCreate,
    CampaignUpdate,
    CampaignWithLists,
    CampaignStats,
    CampaignAction
)
from .template import (
    Template,
    TemplateCreate,
    TemplateUpdate,
    TemplateRender,
    TemplateRendered,
    TemplatePreview,
    TemplateStats
)

__all__ = [
    # User schemas
    "User",
    "UserCreate",
    "UserUpdate",
    "UserLogin",
    "Token",
    "TokenData",
    # Subscriber schemas
    "Subscriber",
    "SubscriberCreate",
    "SubscriberUpdate",
    "SubscriberWithLists",
    "SubscriberImport",
    "SubscriberStats",
    # List schemas
    "List",
    "ListCreate",
    "ListUpdate",
    "ListSimple",
    "ListWithSubscribers",
    "ListStats",
    # Campaign schemas
    "Campaign",
    "CampaignCreate",
    "CampaignUpdate",
    "CampaignWithLists",
    "CampaignStats",
    "CampaignAction",
    # Template schemas
    "Template",
    "TemplateCreate",
    "TemplateUpdate",
    "TemplateRender",
    "TemplateRendered",
    "TemplatePreview",
    "TemplateStats",
]