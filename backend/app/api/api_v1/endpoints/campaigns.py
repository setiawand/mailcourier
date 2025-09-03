from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.campaign import Campaign, CampaignCreate, CampaignUpdate
from app.schemas.user import User
from app.services import campaign_service, user_service

router = APIRouter()

@router.get("/", response_model=List[Campaign])
def read_campaigns(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Retrieve campaigns.
    """
    campaigns = campaign_service.get_multi(db, skip=skip, limit=limit)
    return campaigns

@router.post("/", response_model=Campaign)
def create_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_in: CampaignCreate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Create new campaign.
    """
    campaign = campaign_service.create(db, obj_in=campaign_in)
    return campaign

@router.put("/{campaign_id}", response_model=Campaign)
def update_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: int,
    campaign_in: CampaignUpdate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Update a campaign.
    """
    campaign = campaign_service.get(db, id=campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    campaign = campaign_service.update(db, db_obj=campaign, obj_in=campaign_in)
    return campaign

@router.get("/{campaign_id}", response_model=Campaign)
def read_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Get campaign by ID.
    """
    campaign = campaign_service.get(db, id=campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign

@router.delete("/{campaign_id}")
def delete_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Delete a campaign.
    """
    campaign = campaign_service.get(db, id=campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    campaign = campaign_service.remove(db, id=campaign_id)
    return {"message": "Campaign deleted successfully"}

@router.post("/{campaign_id}/start")
def start_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Start a campaign.
    """
    campaign = campaign_service.get(db, id=campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Implement campaign start logic with Celery
    campaign = campaign_service.start_campaign(db, campaign_id=campaign_id)
    return {"message": "Campaign started successfully", "campaign": campaign}

@router.post("/{campaign_id}/pause")
def pause_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Pause a campaign.
    """
    campaign = campaign_service.get(db, id=campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    campaign = campaign_service.pause_campaign(db, campaign_id=campaign_id)
    return {"message": "Campaign paused successfully", "campaign": campaign}