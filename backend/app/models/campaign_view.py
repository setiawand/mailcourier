from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class CampaignView(Base):
    """Campaign view tracking model for email opens"""
    
    __tablename__ = "campaign_views"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    subscriber_id = Column(Integer, ForeignKey("subscribers.id", ondelete="CASCADE"), nullable=False)
    
    # Tracking information
    user_agent = Column(String(500), nullable=True)
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    campaign = relationship("Campaign", back_populates="views")
    subscriber = relationship("Subscriber", back_populates="campaign_views")
    
    # Indexes
    __table_args__ = (
        Index('idx_campaign_view_campaign_id', 'campaign_id'),
        Index('idx_campaign_view_subscriber_id', 'subscriber_id'),
        Index('idx_campaign_view_created_at', 'created_at'),
        Index('idx_campaign_view_campaign_subscriber', 'campaign_id', 'subscriber_id'),
    )
    
    def __repr__(self):
        return f"<CampaignView(id={self.id}, campaign_id={self.campaign_id}, subscriber_id={self.subscriber_id})>"