"""Database models"""

from app.core.database import Base
from .user import User
from .subscriber import Subscriber
from .list import List
from .subscription import Subscription
from .template import Template
from .campaign import Campaign, campaign_lists
from .campaign_view import CampaignView

__all__ = [
    "Base",
    "User",
    "Subscriber",
    "List",
    "Subscription",
    "Template",
    "Campaign",
    "CampaignView",
    "campaign_lists",
]