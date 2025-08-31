from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Index, Table
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base


# Association table for many-to-many relationship between campaigns and lists
campaign_lists = Table(
    'campaign_lists',
    Base.metadata,
    Column('campaign_id', Integer, ForeignKey('campaigns.id', ondelete='CASCADE'), primary_key=True),
    Column('list_id', Integer, ForeignKey('lists.id', ondelete='CASCADE'), primary_key=True)
)


class Campaign(Base):
    """Email campaign model"""
    
    __tablename__ = "campaigns"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False, index=True)
    
    # Campaign content
    subject = Column(String(500), nullable=False)
    from_email = Column(String(255), nullable=False)
    from_name = Column(String(255), nullable=True)
    reply_to = Column(String(255), nullable=True)
    
    # Campaign body
    body = Column(Text, nullable=False)
    alt_body = Column(Text, nullable=True)  # Plain text version
    
    # Campaign settings
    type = Column(String(20), default="regular", nullable=False)  # regular, optin
    content_type = Column(String(20), default="richtext", nullable=False)  # richtext, html, markdown, plain
    status = Column(String(20), default="draft", nullable=False)  # draft, scheduled, running, paused, finished, cancelled
    
    # Template
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="SET NULL"), nullable=True)
    
    # Scheduling
    send_at = Column(DateTime(timezone=True), nullable=True)
    
    # Statistics
    to_send = Column(Integer, default=0, nullable=False)
    sent = Column(Integer, default=0, nullable=False)
    max_subscriber_id = Column(Integer, default=0, nullable=False)
    last_subscriber_id = Column(Integer, default=0, nullable=False)
    
    # Creator
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    template = relationship("Template", back_populates="campaigns")
    created_by_user = relationship("User", back_populates="campaigns")
    lists = relationship("List", secondary=campaign_lists, back_populates="campaigns")
    views = relationship("CampaignView", back_populates="campaign")
    
    # Indexes
    __table_args__ = (
        Index('idx_campaign_status', 'status'),
        Index('idx_campaign_created_at', 'created_at'),
        Index('idx_campaign_send_at', 'send_at'),
        Index('idx_campaign_name', 'name'),
    )
    
    def __repr__(self):
        return f"<Campaign(id={self.id}, name='{self.name}', status='{self.status}')>"
    
    @property
    def open_rate(self):
        """Calculate open rate percentage"""
        if self.sent == 0:
            return 0.0
        unique_views = len(set(view.subscriber_id for view in self.views))
        return (unique_views / self.sent) * 100
    
    @property
    def total_views(self):
        """Get total number of views"""
        return len(self.views)
    
    @property
    def unique_views(self):
        """Get number of unique subscribers who viewed"""
        return len(set(view.subscriber_id for view in self.views))
    
    def start(self):
        """Start the campaign"""
        self.status = "running"
        self.started_at = func.now()
    
    def finish(self):
        """Finish the campaign"""
        self.status = "finished"
        self.finished_at = func.now()
    
    def pause(self):
        """Pause the campaign"""
        self.status = "paused"
    
    def cancel(self):
        """Cancel the campaign"""
        self.status = "cancelled"
        self.finished_at = func.now()