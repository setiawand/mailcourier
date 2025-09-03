from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class CampaignList(Base):
    __tablename__ = "campaign_lists"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    list_id = Column(Integer, ForeignKey("lists.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    campaign = relationship("Campaign", back_populates="campaign_lists")
    mailing_list = relationship("MailingList", back_populates="campaign_lists")

class SubscriberList(Base):
    __tablename__ = "subscriber_lists"

    id = Column(Integer, primary_key=True, index=True)
    subscriber_id = Column(Integer, ForeignKey("subscribers.id"), nullable=False)
    list_id = Column(Integer, ForeignKey("lists.id"), nullable=False)
    status = Column(String, default="confirmed")  # confirmed, unconfirmed, unsubscribed
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    subscriber = relationship("Subscriber", back_populates="subscriber_lists")
    mailing_list = relationship("MailingList", back_populates="subscriber_lists")