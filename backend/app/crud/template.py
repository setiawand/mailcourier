from typing import List, Optional, Dict, Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, text
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.template import Template
from app.models.campaign import Campaign
from app.schemas.template import TemplateCreate, TemplateUpdate


class CRUDTemplate(CRUDBase[Template, TemplateCreate, TemplateUpdate]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[Template]:
        """Get template by name"""
        result = await db.execute(
            select(self.model).where(self.model.name == name)
        )
        return result.scalar_one_or_none()
    
    async def get_multi_with_filters(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        template_type: Optional[str] = None,
        order_by: str = "created_at",
        order_dir: str = "desc"
    ) -> List[Template]:
        """Get templates with filters"""
        query = select(self.model).options(selectinload(self.model.user))
        
        # Apply filters
        conditions = []
        
        if search:
            search_term = f"%{search}%"
            conditions.append(
                or_(
                    self.model.name.ilike(search_term),
                    self.model.subject.ilike(search_term),
                    self.model.body.ilike(search_term)
                )
            )
        
        if template_type:
            conditions.append(self.model.type == template_type)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Apply ordering
        if hasattr(self.model, order_by):
            order_column = getattr(self.model, order_by)
            if order_dir.lower() == "desc":
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column.asc())
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_stats(self, db: AsyncSession) -> Dict[str, int]:
        """Get template statistics"""
        # Total templates
        total_result = await db.execute(
            select(func.count(self.model.id))
        )
        total = total_result.scalar() or 0
        
        # Campaign templates
        campaign_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.type == "campaign")
        )
        campaign = campaign_result.scalar() or 0
        
        # Transactional templates
        transactional_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.type == "transactional")
        )
        transactional = transactional_result.scalar() or 0
        
        # Default templates
        default_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.is_default == True)
        )
        default = default_result.scalar() or 0
        
        return {
            'total': total,
            'campaign': campaign,
            'transactional': transactional,
            'default': default
        }
    
    async def get_default_template(self, db: AsyncSession, *, template_type: str) -> Optional[Template]:
        """Get default template for a specific type"""
        result = await db.execute(
            select(self.model)
            .where(
                and_(
                    self.model.type == template_type,
                    self.model.is_default == True
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def set_as_default(
        self, 
        db: AsyncSession, 
        *, 
        template_id: int
    ) -> bool:
        """Set template as default for its type"""
        try:
            template = await self.get(db, id=template_id)
            if not template:
                return False
            
            # Remove default flag from other templates of the same type
            await db.execute(
                text(
                    "UPDATE templates SET is_default = false "
                    "WHERE type = :template_type AND id != :template_id"
                ).bindparam(
                    template_type=template.type,
                    template_id=template_id
                )
            )
            
            # Set this template as default
            template.is_default = True
            await db.commit()
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def check_name_exists(
        self, 
        db: AsyncSession, 
        *, 
        name: str, 
        exclude_id: Optional[int] = None
    ) -> bool:
        """Check if template name already exists"""
        query = select(self.model.id).where(self.model.name == name)
        
        if exclude_id:
            query = query.where(self.model.id != exclude_id)
        
        result = await db.execute(query)
        return result.scalar_one_or_none() is not None
    
    async def can_delete(self, db: AsyncSession, *, template_id: int) -> bool:
        """Check if template can be deleted"""
        template = await self.get(db, id=template_id)
        if not template:
            return False
        
        # Cannot delete default templates
        if template.is_default:
            return False
        
        # Check for active campaigns using this template
        campaigns_result = await db.execute(
            select(func.count(Campaign.id))
            .where(
                and_(
                    Campaign.template_id == template_id,
                    Campaign.status.in_(["draft", "running", "paused"])
                )
            )
        )
        
        active_campaigns = campaigns_result.scalar() or 0
        return active_campaigns == 0
    
    async def render_template(
        self, 
        db: AsyncSession, 
        *, 
        template_id: int, 
        data: Dict[str, Any]
    ) -> Optional[Dict[str, str]]:
        """Render template with provided data"""
        template = await self.get(db, id=template_id)
        if not template:
            return None
        
        try:
            # Simple variable replacement
            # In a real implementation, you might use Jinja2 or similar
            rendered_subject = template.subject or ""
            rendered_body = template.body or ""
            
            # Replace variables in subject and body
            for key, value in data.items():
                placeholder = f"{{{{ {key} }}}}"
                rendered_subject = rendered_subject.replace(placeholder, str(value))
                rendered_body = rendered_body.replace(placeholder, str(value))
            
            return {
                'subject': rendered_subject,
                'body': rendered_body
            }
            
        except Exception:
            return None
    
    async def preview_template(
        self, 
        db: AsyncSession, 
        *, 
        template_id: int
    ) -> Optional[Dict[str, str]]:
        """Preview template with sample data"""
        sample_data = {
            'subscriber.name': 'John Doe',
            'subscriber.email': 'john@example.com',
            'subscriber.first_name': 'John',
            'subscriber.last_name': 'Doe',
            'campaign.name': 'Sample Campaign',
            'unsubscribe_url': 'https://example.com/unsubscribe/sample'
        }
        
        return await self.render_template(
            db, 
            template_id=template_id, 
            data=sample_data
        )
    
    async def duplicate_template(
        self, 
        db: AsyncSession, 
        *, 
        template_id: int, 
        new_name: str,
        user_id: int
    ) -> Optional[Template]:
        """Duplicate an existing template"""
        try:
            original = await self.get(db, id=template_id)
            if not original:
                return None
            
            # Create new template data
            template_data = {
                'name': new_name,
                'subject': original.subject,
                'body': original.body,
                'type': original.type,
                'is_default': False,  # Duplicated templates are never default
                'user_id': user_id
            }
            
            # Create new template
            new_template = self.model(**template_data)
            db.add(new_template)
            await db.commit()
            await db.refresh(new_template)
            
            return new_template
            
        except Exception:
            await db.rollback()
            return None
    
    async def search_templates(
        self,
        db: AsyncSession,
        *,
        query: str,
        limit: int = 10
    ) -> List[Template]:
        """Search templates by name, subject, or body"""
        search_term = f"%{query}%"
        
        result = await db.execute(
            select(self.model)
            .where(
                or_(
                    self.model.name.ilike(search_term),
                    self.model.subject.ilike(search_term),
                    self.model.body.ilike(search_term)
                )
            )
            .limit(limit)
        )
        
        return result.scalars().all()
    
    async def get_templates_by_type(
        self, 
        db: AsyncSession, 
        *, 
        template_type: str
    ) -> List[Template]:
        """Get all templates of a specific type"""
        result = await db.execute(
            select(self.model)
            .where(self.model.type == template_type)
            .order_by(self.model.name.asc())
        )
        return result.scalars().all()
    
    async def get_user_templates(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Template]:
        """Get templates created by a specific user"""
        result = await db.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .order_by(self.model.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def validate_template_syntax(
        self, 
        db: AsyncSession, 
        *, 
        template_id: int
    ) -> Dict[str, Any]:
        """Validate template syntax and variables"""
        template = await self.get(db, id=template_id)
        if not template:
            return {'valid': False, 'errors': ['Template not found']}
        
        errors = []
        warnings = []
        
        # Check for basic template structure
        if not template.body:
            errors.append('Template body is empty')
        
        # Check for unsubscribe link (required for campaigns)
        if template.type == 'campaign':
            if 'unsubscribe_url' not in (template.body or ''):
                warnings.append('No unsubscribe link found in template')
        
        # Check for common variables
        body = template.body or ''
        subject = template.subject or ''
        
        # Find all variables in template
        import re
        variable_pattern = r'\{\{\s*([^}]+)\s*\}\}'
        
        body_variables = set(re.findall(variable_pattern, body))
        subject_variables = set(re.findall(variable_pattern, subject))
        
        all_variables = body_variables.union(subject_variables)
        
        # Check for unknown variables
        known_variables = {
            'subscriber.name', 'subscriber.email', 'subscriber.first_name', 
            'subscriber.last_name', 'campaign.name', 'unsubscribe_url'
        }
        
        unknown_variables = all_variables - known_variables
        if unknown_variables:
            warnings.append(f'Unknown variables found: {", ".join(unknown_variables)}')
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'variables': list(all_variables)
        }


template = CRUDTemplate(Template)