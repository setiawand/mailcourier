from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from jinja2 import Environment, BaseLoader, TemplateError, select_autoescape
from jinja2.sandbox import SandboxedEnvironment
from app.models.template import Template
from app.schemas.template import TemplateCreate, TemplateUpdate
from app.models.subscriber import Subscriber
from app.models.campaign import Campaign
import logging

logger = logging.getLogger(__name__)


class StringTemplateLoader(BaseLoader):
    """Custom Jinja2 loader for string templates"""
    
    def __init__(self, template_string: str):
        self.template_string = template_string
    
    def get_source(self, environment, template):
        return self.template_string, None, lambda: True


class TemplateService:
    def __init__(self):
        # Initialize Jinja2 environment with security sandbox
        self.jinja_env = SandboxedEnvironment(
            autoescape=select_autoescape(['html', 'xml']),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Add custom filters and functions
        self.jinja_env.filters.update({
            'currency': self._format_currency,
            'date_format': self._format_date,
            'truncate_words': self._truncate_words,
        })
        
        self.jinja_env.globals.update({
            'unsubscribe_url': self._generate_unsubscribe_url,
            'web_version_url': self._generate_web_version_url,
        })
    
    def _format_currency(self, value: float, currency: str = 'USD') -> str:
        """Format currency values"""
        try:
            return f"{currency} {value:,.2f}"
        except (ValueError, TypeError):
            return str(value)
    
    def _format_date(self, value, format_string: str = '%Y-%m-%d') -> str:
        """Format date values"""
        try:
            if hasattr(value, 'strftime'):
                return value.strftime(format_string)
            return str(value)
        except (ValueError, AttributeError):
            return str(value)
    
    def _truncate_words(self, text: str, length: int = 50) -> str:
        """Truncate text to specified word count"""
        if not text:
            return ''
        words = text.split()
        if len(words) <= length:
            return text
        return ' '.join(words[:length]) + '...'
    
    def _generate_unsubscribe_url(self, subscriber_uuid: str = None) -> str:
        """Generate unsubscribe URL for subscriber"""
        if subscriber_uuid:
            return f"/unsubscribe/{subscriber_uuid}"
        return "/unsubscribe"
    
    def _generate_web_version_url(self, campaign_uuid: str = None) -> str:
        """Generate web version URL for campaign"""
        if campaign_uuid:
            return f"/campaign/{campaign_uuid}/view"
        return "/"

    def get(self, db: Session, id: int) -> Optional[Template]:
        return db.query(Template).filter(Template.id == id).first()

    def get_by_name(self, db: Session, *, name: str) -> Optional[Template]:
        return db.query(Template).filter(Template.name == name).first()

    def get_multi(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[Template]:
        return db.query(Template).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: TemplateCreate) -> Template:
        db_obj = Template(
            name=obj_in.name,
            type=obj_in.type,
            subject=obj_in.subject,
            body=obj_in.body,
            is_default=obj_in.is_default or False
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: Template,
        obj_in: TemplateUpdate
    ) -> Template:
        if obj_in.name is not None:
            db_obj.name = obj_in.name
        if obj_in.type is not None:
            db_obj.type = obj_in.type
        if obj_in.subject is not None:
            db_obj.subject = obj_in.subject
        if obj_in.body is not None:
            db_obj.body = obj_in.body
        if obj_in.is_default is not None:
            db_obj.is_default = obj_in.is_default
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: int) -> Template:
        obj = db.query(Template).get(id)
        db.delete(obj)
        db.commit()
        return obj
    
    def render_template(self, template: Template, context: Dict[str, Any]) -> str:
        """Render template with Jinja2 using provided context"""
        try:
            # Create template from string
            jinja_template = self.jinja_env.from_string(template.body)
            
            # Render with context
            rendered_content = jinja_template.render(**context)
            
            logger.info(f"Successfully rendered template {template.id}")
            return rendered_content
            
        except TemplateError as e:
            logger.error(f"Template rendering error for template {template.id}: {str(e)}")
            raise ValueError(f"Template rendering failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error rendering template {template.id}: {str(e)}")
            raise ValueError(f"Template rendering failed: {str(e)}")
    
    def render_subject(self, template: Template, context: Dict[str, Any]) -> str:
        """Render template subject with Jinja2 using provided context"""
        if not template.subject:
            return ""
            
        try:
            # Create template from subject string
            jinja_template = self.jinja_env.from_string(template.subject)
            
            # Render with context
            rendered_subject = jinja_template.render(**context)
            
            return rendered_subject
            
        except TemplateError as e:
            logger.error(f"Subject rendering error for template {template.id}: {str(e)}")
            raise ValueError(f"Subject rendering failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error rendering subject for template {template.id}: {str(e)}")
            raise ValueError(f"Subject rendering failed: {str(e)}")
    
    def validate_template_syntax(self, template_body: str, template_subject: str = None) -> Dict[str, Any]:
        """Validate Jinja2 template syntax"""
        errors = []
        warnings = []
        
        # Validate body syntax
        try:
            self.jinja_env.from_string(template_body)
        except TemplateError as e:
            errors.append(f"Body syntax error: {str(e)}")
        
        # Validate subject syntax if provided
        if template_subject:
            try:
                self.jinja_env.from_string(template_subject)
            except TemplateError as e:
                errors.append(f"Subject syntax error: {str(e)}")
        
        # Check for common template variables
        required_vars = ['subscriber', 'campaign']
        for var in required_vars:
            if f"{{{{{ var }}}}}" not in template_body and f"{{{{{ var }." not in template_body:
                warnings.append(f"Template may be missing '{var}' variable")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def get_template_context(self, db: Session, subscriber: Subscriber = None, campaign: Campaign = None, **kwargs) -> Dict[str, Any]:
        """Generate template context with subscriber and campaign data"""
        context = {
            'subscriber': {},
            'campaign': {},
            'site': {
                'name': 'MailCourier',
                'url': 'http://localhost:3000',
            },
            **kwargs  # Allow additional context variables
        }
        
        # Add subscriber data
        if subscriber:
            context['subscriber'] = {
                'uuid': str(subscriber.uuid),
                'email': subscriber.email,
                'name': subscriber.name or subscriber.email.split('@')[0],
                'status': subscriber.status,
                'created_at': subscriber.created_at,
                'updated_at': subscriber.updated_at,
            }
        
        # Add campaign data
        if campaign:
            context['campaign'] = {
                'uuid': str(campaign.uuid),
                'name': campaign.name,
                'subject': campaign.subject,
                'created_at': campaign.created_at,
                'updated_at': campaign.updated_at,
            }
        
        return context
    
    def clone_template(self, db: Session, template: Template, new_name: str) -> Template:
        """Clone an existing template with a new name"""
        cloned_template = Template(
            name=new_name,
            type=template.type,
            subject=template.subject,
            body=template.body,
            is_default=False  # Cloned templates are never default
        )
        
        db.add(cloned_template)
        db.commit()
        db.refresh(cloned_template)
        
        logger.info(f"Cloned template {template.id} to new template {cloned_template.id}")
        return cloned_template


# Create template service instance
template_service = TemplateService()