from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base


class Template(Base):
    """Email template model"""
    
    __tablename__ = "templates"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False, index=True)
    
    # Template content
    subject = Column(String(500), nullable=True)
    body = Column(Text, nullable=False)
    
    # Template type and status
    type = Column(String(20), default="campaign", nullable=False)  # campaign, tx (transactional)
    is_default = Column(Boolean, default=False, nullable=False)
    
    # Creator
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    created_by_user = relationship("User", back_populates="templates")
    campaigns = relationship("Campaign", back_populates="template")
    
    # Indexes
    __table_args__ = (
        Index('idx_template_name_type', 'name', 'type'),
        Index('idx_template_created_at', 'created_at'),
        Index('idx_template_is_default', 'is_default'),
    )
    
    def __repr__(self):
        return f"<Template(id={self.id}, name='{self.name}', type='{self.type}')>"
    
    def render(self, context=None):
        """Render template with context variables"""
        if context is None:
            context = {}
        
        # Simple template rendering - in production, use Jinja2
        rendered_subject = self.subject or ""
        rendered_body = self.body or ""
        
        for key, value in context.items():
            placeholder = f"{{{{{key}}}}}"
            rendered_subject = rendered_subject.replace(placeholder, str(value))
            rendered_body = rendered_body.replace(placeholder, str(value))
        
        return {
            "subject": rendered_subject,
            "body": rendered_body
        }