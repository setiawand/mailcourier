from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.template import Template
from app.models.subscriber import Subscriber
from app.schemas.template import (
    Template as TemplateSchema,
    TemplateCreate,
    TemplateUpdate,
    TemplateRender,
    TemplateRendered,
    TemplatePreview,
    TemplateStats
)

router = APIRouter()


@router.get("/", response_model=List[TemplateSchema])
async def read_templates(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search by name or subject"),
    type: Optional[str] = Query(None, regex="^(campaign|transactional)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Retrieve templates with optional filtering"""
    query = select(Template).options(selectinload(Template.created_by_user))
    
    # Apply filters
    conditions = []
    
    if search:
        search_term = f"%{search}%"
        conditions.append(
            or_(
                Template.name.ilike(search_term),
                Template.subject.ilike(search_term)
            )
        )
    
    if type:
        conditions.append(Template.type == type)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.offset(skip).limit(limit).order_by(Template.created_at.desc())
    
    result = await db.execute(query)
    templates = result.scalars().all()
    return templates


@router.post("/", response_model=TemplateSchema)
async def create_template(
    template_in: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Create new template"""
    # Check if template with same name already exists
    result = await db.execute(
        select(Template).where(Template.name == template_in.name)
    )
    existing_template = result.scalar_one_or_none()
    
    if existing_template:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Template with this name already exists"
        )
    
    # Create template
    template_data = template_in.dict()
    template_data["created_by"] = current_user.id
    template = Template(**template_data)
    
    db.add(template)
    await db.commit()
    await db.refresh(template)
    return template


@router.get("/stats", response_model=TemplateStats)
async def get_template_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get template statistics"""
    # Total templates
    total_result = await db.execute(select(func.count(Template.id)))
    total = total_result.scalar()
    
    # Templates by type
    campaign_result = await db.execute(
        select(func.count(Template.id)).where(Template.type == "campaign")
    )
    campaign = campaign_result.scalar()
    
    transactional_result = await db.execute(
        select(func.count(Template.id)).where(Template.type == "transactional")
    )
    transactional = transactional_result.scalar()
    
    # Default templates
    default_result = await db.execute(
        select(func.count(Template.id)).where(Template.is_default == True)
    )
    default = default_result.scalar()
    
    return TemplateStats(
        total=total,
        campaign=campaign,
        transactional=transactional,
        default=default
    )


@router.get("/default", response_model=List[TemplateSchema])
async def get_default_templates(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get default templates"""
    result = await db.execute(
        select(Template)
        .options(selectinload(Template.created_by_user))
        .where(Template.is_default == True)
        .order_by(Template.name)
    )
    templates = result.scalars().all()
    return templates


@router.get("/{template_id}", response_model=TemplateSchema)
async def read_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get template by ID"""
    result = await db.execute(
        select(Template)
        .options(selectinload(Template.created_by_user))
        .where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return template


@router.put("/{template_id}", response_model=TemplateSchema)
async def update_template(
    template_id: int,
    template_in: TemplateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update template"""
    result = await db.execute(
        select(Template).where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Check if name is being changed and if it conflicts
    if template_in.name and template_in.name != template.name:
        name_check = await db.execute(
            select(Template).where(
                and_(
                    Template.name == template_in.name,
                    Template.id != template_id
                )
            )
        )
        existing_template = name_check.scalar_one_or_none()
        
        if existing_template:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Template with this name already exists"
            )
    
    # Update fields
    update_data = template_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)
    
    template.updated_at = func.now()
    await db.commit()
    await db.refresh(template)
    return template


@router.delete("/{template_id}")
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Delete template"""
    result = await db.execute(
        select(Template).where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Check if template is being used by any campaigns
    from app.models.campaign import Campaign
    campaign_result = await db.execute(
        select(Campaign).where(
            and_(
                Campaign.template_id == template_id,
                Campaign.status.in_(["draft", "scheduled", "running"])
            )
        )
    )
    active_campaigns = campaign_result.scalars().all()
    
    if active_campaigns:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete template that is being used by active campaigns"
        )
    
    # Don't allow deletion of default templates
    if template.is_default:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete default templates"
        )
    
    await db.delete(template)
    await db.commit()
    return {"message": "Template deleted successfully"}


@router.post("/{template_id}/render", response_model=TemplateRendered)
async def render_template(
    template_id: int,
    render_data: TemplateRender,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Render template with provided data"""
    result = await db.execute(
        select(Template).where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    try:
        # Use the template's render method
        rendered_content = template.render(render_data.variables)
        
        return TemplateRendered(
            subject=template.subject,
            body=rendered_content,
            variables_used=render_data.variables
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Template rendering failed: {str(e)}"
        )


@router.get("/{template_id}/preview", response_model=TemplatePreview)
async def preview_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Preview template with sample data"""
    result = await db.execute(
        select(Template).where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Get sample subscriber for preview
    subscriber_result = await db.execute(
        select(Subscriber).limit(1)
    )
    sample_subscriber = subscriber_result.scalar_one_or_none()
    
    # Create sample variables
    sample_variables = {
        "subscriber": {
            "name": sample_subscriber.name if sample_subscriber else "John Doe",
            "email": sample_subscriber.email if sample_subscriber else "john@example.com",
            "first_name": sample_subscriber.first_name if sample_subscriber else "John",
            "last_name": sample_subscriber.last_name if sample_subscriber else "Doe"
        },
        "campaign": {
            "name": "Sample Campaign",
            "unsubscribe_url": "https://example.com/unsubscribe"
        },
        "organization": {
            "name": "Your Organization",
            "address": "123 Main St, City, State 12345"
        }
    }
    
    try:
        # Render template with sample data
        rendered_content = template.render(sample_variables)
        
        return TemplatePreview(
            subject=template.subject,
            body=rendered_content,
            sample_variables=sample_variables
        )
    except Exception as e:
        # If rendering fails, return raw content
        return TemplatePreview(
            subject=template.subject,
            body=template.body,
            sample_variables=sample_variables,
            render_error=str(e)
        )


@router.post("/{template_id}/duplicate", response_model=TemplateSchema)
async def duplicate_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Duplicate an existing template"""
    result = await db.execute(
        select(Template).where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Create new template with copied data
    new_name = f"{template.name} (Copy)"
    
    # Ensure unique name
    counter = 1
    while True:
        name_check = await db.execute(
            select(Template).where(Template.name == new_name)
        )
        existing = name_check.scalar_one_or_none()
        
        if not existing:
            break
        
        counter += 1
        new_name = f"{template.name} (Copy {counter})"
    
    # Create duplicate
    duplicate_template = Template(
        name=new_name,
        subject=template.subject,
        body=template.body,
        type=template.type,
        is_default=False,  # Duplicates are never default
        created_by=current_user.id
    )
    
    db.add(duplicate_template)
    await db.commit()
    await db.refresh(duplicate_template)
    return duplicate_template


@router.post("/{template_id}/set-default")
async def set_default_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Set template as default for its type"""
    result = await db.execute(
        select(Template).where(Template.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Remove default flag from other templates of the same type
    await db.execute(
        select(Template)
        .where(
            and_(
                Template.type == template.type,
                Template.is_default == True,
                Template.id != template_id
            )
        )
        .update({Template.is_default: False})
    )
    
    # Set this template as default
    template.is_default = True
    await db.commit()
    
    return {"message": f"Template '{template.name}' set as default for {template.type} templates"}