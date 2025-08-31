from typing import Any, List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.campaign import Campaign
from app.models.template import Template
from app.models.list import List as MailingList
from app.models.subscriber import Subscriber
from app.models.subscription import Subscription
from app.schemas.campaign import (
    Campaign as CampaignSchema,
    CampaignCreate,
    CampaignUpdate,
    CampaignWithLists,
    CampaignStats,
    CampaignAction
)

router = APIRouter()


@router.get("/", response_model=List[CampaignSchema])
async def read_campaigns(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search by name or subject"),
    status: Optional[str] = Query(None, regex="^(draft|scheduled|running|paused|finished|cancelled)$"),
    type: Optional[str] = Query(None, regex="^(regular|optin)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Retrieve campaigns with optional filtering"""
    query = select(Campaign).options(
        selectinload(Campaign.template),
        selectinload(Campaign.created_by_user),
        selectinload(Campaign.lists)
    )
    
    # Apply filters
    conditions = []
    
    if search:
        search_term = f"%{search}%"
        conditions.append(
            or_(
                Campaign.name.ilike(search_term),
                Campaign.subject.ilike(search_term)
            )
        )
    
    if status:
        conditions.append(Campaign.status == status)
    
    if type:
        conditions.append(Campaign.type == type)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.offset(skip).limit(limit).order_by(Campaign.created_at.desc())
    
    result = await db.execute(query)
    campaigns = result.scalars().all()
    return campaigns


@router.post("/", response_model=CampaignSchema)
async def create_campaign(
    campaign_in: CampaignCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Create new campaign"""
    # Check if campaign with same name already exists
    result = await db.execute(
        select(Campaign).where(Campaign.name == campaign_in.name)
    )
    existing_campaign = result.scalar_one_or_none()
    
    if existing_campaign:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign with this name already exists"
        )
    
    # Validate template exists if provided
    if campaign_in.template_id:
        template_result = await db.execute(
            select(Template).where(Template.id == campaign_in.template_id)
        )
        template = template_result.scalar_one_or_none()
        
        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Template not found"
            )
    
    # Validate lists exist
    if campaign_in.lists:
        for list_id in campaign_in.lists:
            list_result = await db.execute(
                select(MailingList).where(MailingList.id == list_id)
            )
            mailing_list = list_result.scalar_one_or_none()
            
            if not mailing_list:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"List with ID {list_id} not found"
                )
    
    # Create campaign
    campaign_data = campaign_in.dict(exclude={"lists"})
    campaign_data["created_by"] = current_user.id
    campaign = Campaign(**campaign_data)
    
    db.add(campaign)
    await db.flush()  # Get the ID
    
    # Add lists to campaign
    if campaign_in.lists:
        for list_id in campaign_in.lists:
            list_result = await db.execute(
                select(MailingList).where(MailingList.id == list_id)
            )
            mailing_list = list_result.scalar_one_or_none()
            if mailing_list:
                campaign.lists.append(mailing_list)
    
    await db.commit()
    await db.refresh(campaign)
    return campaign


@router.get("/stats", response_model=CampaignStats)
async def get_campaign_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get campaign statistics"""
    # Total campaigns
    total_result = await db.execute(select(func.count(Campaign.id)))
    total = total_result.scalar()
    
    # Campaigns by status
    draft_result = await db.execute(
        select(func.count(Campaign.id)).where(Campaign.status == "draft")
    )
    draft = draft_result.scalar()
    
    running_result = await db.execute(
        select(func.count(Campaign.id)).where(Campaign.status == "running")
    )
    running = running_result.scalar()
    
    finished_result = await db.execute(
        select(func.count(Campaign.id)).where(Campaign.status == "finished")
    )
    finished = finished_result.scalar()
    
    # Total emails sent
    sent_result = await db.execute(
        select(func.sum(Campaign.sent)).where(Campaign.sent.isnot(None))
    )
    total_sent = sent_result.scalar() or 0
    
    return CampaignStats(
        total=total,
        draft=draft,
        running=running,
        finished=finished,
        total_sent=total_sent
    )


@router.get("/{campaign_id}", response_model=CampaignWithLists)
async def read_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get campaign by ID with associated lists"""
    result = await db.execute(
        select(Campaign)
        .options(
            selectinload(Campaign.template),
            selectinload(Campaign.created_by_user),
            selectinload(Campaign.lists)
        )
        .where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    return campaign


@router.put("/{campaign_id}", response_model=CampaignSchema)
async def update_campaign(
    campaign_id: int,
    campaign_in: CampaignUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update campaign"""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Check if campaign can be updated (only draft campaigns can be fully updated)
    if campaign.status not in ["draft", "paused"] and campaign_in.dict(exclude_unset=True):
        # Only allow limited updates for non-draft campaigns
        allowed_fields = {"name", "description"}
        update_fields = set(campaign_in.dict(exclude_unset=True).keys())
        
        if not update_fields.issubset(allowed_fields):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only update name and description for non-draft campaigns"
            )
    
    # Check if name is being changed and if it conflicts
    if campaign_in.name and campaign_in.name != campaign.name:
        name_check = await db.execute(
            select(Campaign).where(
                and_(
                    Campaign.name == campaign_in.name,
                    Campaign.id != campaign_id
                )
            )
        )
        existing_campaign = name_check.scalar_one_or_none()
        
        if existing_campaign:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Campaign with this name already exists"
            )
    
    # Validate template if being updated
    if campaign_in.template_id:
        template_result = await db.execute(
            select(Template).where(Template.id == campaign_in.template_id)
        )
        template = template_result.scalar_one_or_none()
        
        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Template not found"
            )
    
    # Update fields
    update_data = campaign_in.dict(exclude_unset=True, exclude={"lists"})
    for field, value in update_data.items():
        setattr(campaign, field, value)
    
    # Update lists if provided and campaign is draft
    if campaign_in.lists is not None and campaign.status == "draft":
        # Clear existing lists
        campaign.lists.clear()
        
        # Add new lists
        for list_id in campaign_in.lists:
            list_result = await db.execute(
                select(MailingList).where(MailingList.id == list_id)
            )
            mailing_list = list_result.scalar_one_or_none()
            
            if not mailing_list:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"List with ID {list_id} not found"
                )
            
            campaign.lists.append(mailing_list)
    
    campaign.updated_at = func.now()
    await db.commit()
    await db.refresh(campaign)
    return campaign


@router.delete("/{campaign_id}")
async def delete_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Delete campaign"""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Only allow deletion of draft or finished campaigns
    if campaign.status not in ["draft", "finished", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only delete draft, finished, or cancelled campaigns"
        )
    
    await db.delete(campaign)
    await db.commit()
    return {"message": "Campaign deleted successfully"}


@router.post("/{campaign_id}/start")
async def start_campaign(
    campaign_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Start campaign"""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Check if campaign can be started
    if campaign.status not in ["draft", "paused"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign can only be started from draft or paused status"
        )
    
    # Validate campaign has required fields
    if not campaign.subject or not campaign.body:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign must have subject and body to start"
        )
    
    if not campaign.lists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign must have at least one list to start"
        )
    
    # Start campaign
    campaign.start()
    await db.commit()
    
    # Add background task to process campaign
    # background_tasks.add_task(process_campaign, campaign_id)
    
    return {"message": "Campaign started successfully"}


@router.post("/{campaign_id}/pause")
async def pause_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Pause campaign"""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    if campaign.status != "running":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only pause running campaigns"
        )
    
    campaign.pause()
    await db.commit()
    return {"message": "Campaign paused successfully"}


@router.post("/{campaign_id}/cancel")
async def cancel_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Cancel campaign"""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    if campaign.status not in ["draft", "scheduled", "running", "paused"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel finished or already cancelled campaigns"
        )
    
    campaign.cancel()
    await db.commit()
    return {"message": "Campaign cancelled successfully"}


@router.post("/{campaign_id}/test")
async def send_test_campaign(
    campaign_id: int,
    action: CampaignAction,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Send test email for campaign"""
    result = await db.execute(
        select(Campaign)
        .options(selectinload(Campaign.template))
        .where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    if not campaign.subject or not campaign.body:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign must have subject and body to send test"
        )
    
    # TODO: Implement actual email sending logic
    # For now, just return success message
    
    return {
        "message": f"Test email sent to {action.test_email}",
        "subject": campaign.subject,
        "from_email": campaign.from_email
    }


@router.get("/{campaign_id}/preview")
async def preview_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Preview campaign content"""
    result = await db.execute(
        select(Campaign)
        .options(selectinload(Campaign.template))
        .where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Get sample subscriber for preview
    subscriber_result = await db.execute(
        select(Subscriber).limit(1)
    )
    sample_subscriber = subscriber_result.scalar_one_or_none()
    
    # Render content with sample data
    rendered_body = campaign.body
    if sample_subscriber:
        # Simple template variable replacement
        rendered_body = rendered_body.replace("{{ subscriber.name }}", sample_subscriber.name or "Subscriber")
        rendered_body = rendered_body.replace("{{ subscriber.email }}", sample_subscriber.email)
        rendered_body = rendered_body.replace("{{ subscriber.first_name }}", sample_subscriber.first_name or "")
        rendered_body = rendered_body.replace("{{ subscriber.last_name }}", sample_subscriber.last_name or "")
    
    return {
        "subject": campaign.subject,
        "body": rendered_body,
        "from_email": campaign.from_email,
        "from_name": campaign.from_name,
        "template_id": campaign.template_id
    }