from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base


class Subscriber(Base):
    """Subscriber model for managing newsletter subscribers"""
    
    __tablename__ = "subscribers"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    
    # Personal information
    name = Column(String(255), nullable=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    
    # Status
    status = Column(String(20), default="enabled", nullable=False)  # enabled, disabled, blocklisted
    
    # Custom attributes (JSON field for flexible data)
    attributes = Column(JSON, default=dict, nullable=False)
    
    # Subscription preferences
    preconfirm_subscriptions = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="subscriber", cascade="all, delete-orphan")
    campaign_views = relationship("CampaignView", back_populates="subscriber")
    
    # Indexes
    __table_args__ = (
        Index('idx_subscriber_email_status', 'email', 'status'),
        Index('idx_subscriber_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Subscriber(id={self.id}, email='{self.email}', status='{self.status}')>"
    
    @property
    def full_name(self):
        """Get full name from first_name and last_name or fallback to name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.name or self.email.split('@')[0]