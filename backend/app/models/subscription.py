from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Subscription(Base):
    """Subscription model linking subscribers to lists"""
    
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    subscriber_id = Column(Integer, ForeignKey("subscribers.id", ondelete="CASCADE"), nullable=False)
    list_id = Column(Integer, ForeignKey("lists.id", ondelete="CASCADE"), nullable=False)
    
    # Subscription status
    status = Column(String(20), default="unconfirmed", nullable=False)  # unconfirmed, confirmed, unsubscribed
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    unsubscribed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    subscriber = relationship("Subscriber", back_populates="subscriptions")
    list = relationship("List", back_populates="subscriptions")
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint('subscriber_id', 'list_id', name='uq_subscriber_list'),
        Index('idx_subscription_status', 'status'),
        Index('idx_subscription_subscriber_id', 'subscriber_id'),
        Index('idx_subscription_list_id', 'list_id'),
        Index('idx_subscription_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Subscription(id={self.id}, subscriber_id={self.subscriber_id}, list_id={self.list_id}, status='{self.status}')>"
    
    def confirm(self):
        """Confirm the subscription"""
        self.status = "confirmed"
        self.confirmed_at = func.now()
    
    def unsubscribe(self):
        """Unsubscribe from the list"""
        self.status = "unsubscribed"
        self.unsubscribed_at = func.now()