from typing import Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.template import Template, TemplateCreate, TemplateUpdate
from app.schemas.user import User
from app.services import template_service, user_service, subscriber_service, campaign_service

router = APIRouter()

@router.get("/", response_model=List[Template])
def read_templates(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Retrieve templates.
    """
    templates = template_service.get_multi(db, skip=skip, limit=limit)
    return templates

@router.post("/", response_model=Template)
def create_template(
    *,
    db: Session = Depends(get_db),
    template_in: TemplateCreate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Create new template.
    """
    template = template_service.create(db, obj_in=template_in)
    return template

@router.put("/{template_id}", response_model=Template)
def update_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    template_in: TemplateUpdate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Update a template.
    """
    template = template_service.get(db, id=template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    template = template_service.update(db, db_obj=template, obj_in=template_in)
    return template

@router.get("/{template_id}", response_model=Template)
def read_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Get template by ID.
    """
    template = template_service.get(db, id=template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template

@router.delete("/{template_id}")
def delete_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Delete a template.
    """
    template = template_service.get(db, id=template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    template = template_service.remove(db, id=template_id)
    return {"message": "Template deleted successfully"}

@router.post("/{template_id}/preview")
def preview_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    context: Dict[str, Any] = Body(default={}),
    subscriber_id: int = Body(default=None),
    campaign_id: int = Body(default=None),
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Preview a template with given context, subscriber, and campaign data.
    """
    template = template_service.get(db, id=template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Get subscriber and campaign if provided
    subscriber = None
    campaign = None
    
    if subscriber_id:
        subscriber = subscriber_service.get(db, id=subscriber_id)
        if not subscriber:
            raise HTTPException(status_code=404, detail="Subscriber not found")
    
    if campaign_id:
        campaign = campaign_service.get(db, id=campaign_id)
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Generate template context
    template_context = template_service.get_template_context(
        db, subscriber=subscriber, campaign=campaign, **context
    )
    
    try:
        rendered_content = template_service.render_template(template, template_context)
        rendered_subject = template_service.render_subject(template, template_context)
        
        return {
            "subject": rendered_subject,
            "content": rendered_content,
            "template_id": template_id,
            "context_used": template_context
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{template_id}/clone", response_model=Template)
def clone_template(
    *,
    db: Session = Depends(get_db),
    template_id: int,
    new_name: str,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Clone an existing template.
    """
    template = template_service.get(db, id=template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    cloned_template = template_service.clone_template(db, template=template, new_name=new_name)
    return cloned_template

@router.post("/validate")
def validate_template(
    *,
    template_body: str = Body(...),
    template_subject: str = Body(default=None),
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Validate Jinja2 template syntax.
    """
    validation_result = template_service.validate_template_syntax(
        template_body=template_body,
        template_subject=template_subject
    )
    
    return validation_result

@router.post("/render")
def render_template_string(
    *,
    db: Session = Depends(get_db),
    template_body: str = Body(...),
    template_subject: str = Body(default=None),
    context: Dict[str, Any] = Body(default={}),
    subscriber_id: int = Body(default=None),
    campaign_id: int = Body(default=None),
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Render a template string with given context (for testing purposes).
    """
    # Create a temporary template object
    from app.models.template import Template as TemplateModel
    temp_template = TemplateModel(
        id=0,
        name="temp",
        subject=template_subject,
        body=template_body
    )
    
    # Get subscriber and campaign if provided
    subscriber = None
    campaign = None
    
    if subscriber_id:
        subscriber = subscriber_service.get(db, id=subscriber_id)
        if not subscriber:
            raise HTTPException(status_code=404, detail="Subscriber not found")
    
    if campaign_id:
        campaign = campaign_service.get(db, id=campaign_id)
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Generate template context
    template_context = template_service.get_template_context(
        db, subscriber=subscriber, campaign=campaign, **context
    )
    
    try:
        rendered_content = template_service.render_template(temp_template, template_context)
        rendered_subject = template_service.render_subject(temp_template, template_context)
        
        return {
            "subject": rendered_subject,
            "content": rendered_content,
            "context_used": template_context
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/variables")
def get_template_variables(
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Get available template variables and their descriptions.
    """
    return {
        "variables": {
            "subscriber": {
                "description": "Subscriber information",
                "fields": {
                    "uuid": "Subscriber unique identifier",
                    "email": "Subscriber email address",
                    "name": "Subscriber name",
                    "status": "Subscriber status (active, inactive, etc.)",
                    "created_at": "Subscriber creation date",
                    "updated_at": "Subscriber last update date"
                }
            },
            "campaign": {
                "description": "Campaign information",
                "fields": {
                    "uuid": "Campaign unique identifier",
                    "name": "Campaign name",
                    "subject": "Campaign subject",
                    "created_at": "Campaign creation date",
                    "updated_at": "Campaign last update date"
                }
            },
            "site": {
                "description": "Site information",
                "fields": {
                    "name": "Site name",
                    "url": "Site URL"
                }
            }
        },
        "filters": {
            "currency": "Format currency values (e.g., {{ price|currency('USD') }})",
            "date_format": "Format date values (e.g., {{ date|date_format('%Y-%m-%d') }})",
            "truncate_words": "Truncate text to specified word count (e.g., {{ text|truncate_words(50) }})"
        },
        "functions": {
            "unsubscribe_url": "Generate unsubscribe URL (e.g., {{ unsubscribe_url(subscriber.uuid) }})",
            "web_version_url": "Generate web version URL (e.g., {{ web_version_url(campaign.uuid) }})"
        },
        "examples": [
            "Hello {{ subscriber.name }}!",
            "Unsubscribe: {{ unsubscribe_url(subscriber.uuid) }}",
            "Campaign: {{ campaign.name }} - {{ campaign.created_at|date_format('%B %d, %Y') }}",
            "Price: {{ product.price|currency('USD') }}"
        ]
    }