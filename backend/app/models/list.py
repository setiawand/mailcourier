from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base


class List(Base):
    """Mailing list model"""
    
    __tablename__ = "lists"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False, index=True)
    type = Column(String(20), default="public", nullable=False)  # public, private
    
    # List configuration
    optin = Column(String(20), default="single", nullable=False)  # single, double
    tags = Column(String(500), nullable=True)  # Comma-separated tags
    
    # Description and content
    description = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="list", cascade="all, delete-orphan")
    campaigns = relationship("Campaign", secondary="campaign_lists", back_populates="lists")
    
    # Indexes
    __table_args__ = (
        Index('idx_list_name_type', 'name', 'type'),
        Index('idx_list_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<List(id={self.id}, name='{self.name}', type='{self.type}')>"
    
    @property
    def subscriber_count(self):
        """Get count of active subscribers"""
        return len([s for s in self.subscriptions if s.status == 'confirmed'])
    
    @property
    def tag_list(self):
        """Get tags as a list"""
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
    
    @tag_list.setter
    def tag_list(self, tags):
        """Set tags from a list"""
        if isinstance(tags, list):
            self.tags = ', '.join(tags)
        else:
            self.tags = tags