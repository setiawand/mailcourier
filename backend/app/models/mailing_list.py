from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class MailingList(Base):
    __tablename__ = "lists"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, default="private")  # private, public
    optin = Column(String, default="single")  # single, double
    tags = Column(JSON, default=[])
    description = Column(String, nullable=True)
    subscriber_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    campaign_lists = relationship("CampaignList", back_populates="mailing_list")
    subscriber_lists = relationship("SubscriberList", back_populates="mailing_list")