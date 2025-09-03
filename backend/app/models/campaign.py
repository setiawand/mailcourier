from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True)
    name = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    from_email = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    content_type = Column(String, default="richtext")
    status = Column(String, default="draft")
    type = Column(String, default="regular")
    tags = Column(JSON, default=[])
    template_id = Column(Integer, ForeignKey("templates.id"), nullable=True)
    messenger = Column(String, default="email")
    
    # Campaign statistics
    to_send = Column(Integer, default=0)
    sent = Column(Integer, default=0)
    max_subscriber_id = Column(Integer, default=0)
    last_subscriber_id = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    send_at = Column(DateTime(timezone=True), nullable=True)  # For scheduled campaigns
    
    # Relationships
    template = relationship("Template", back_populates="campaigns")
    campaign_lists = relationship("CampaignList", back_populates="campaign")
    lists = relationship("MailingList", secondary="campaign_lists", back_populates="campaigns")
    email_logs = relationship("EmailLog", back_populates="campaign")


class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    subscriber_id = Column(Integer, ForeignKey("subscribers.id"), nullable=False)
    email = Column(String, nullable=False)
    status = Column(String, nullable=False)  # sent, failed, bounced, opened, clicked
    error_message = Column(Text, nullable=True)
    task_id = Column(String, nullable=True)  # Celery task ID
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sent_at = Column(DateTime(timezone=True), nullable=True)
    opened_at = Column(DateTime(timezone=True), nullable=True)
    clicked_at = Column(DateTime(timezone=True), nullable=True)
    bounced_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    campaign = relationship("Campaign", back_populates="email_logs")
    subscriber = relationship("Subscriber", back_populates="email_logs")