from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.list import List as MailingList
from app.models.subscription import Subscription
from app.models.subscriber import Subscriber
from app.schemas.list import (
    List as ListSchema,
    ListCreate,
    ListUpdate,
    ListWithSubscribers,
    ListStats,
    ListSimple
)

router = APIRouter()


@router.get("/", response_model=List[ListSchema])
async def read_lists(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search by name or description"),
    type: Optional[str] = Query(None, regex="^(private|public)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Retrieve lists with optional filtering"""
    query = select(MailingList)
    
    # Apply filters
    conditions = []
    
    if search:
        search_term = f"%{search}%"
        conditions.append(
            or_(
                MailingList.name.ilike(search_term),
                MailingList.description.ilike(search_term)
            )
        )
    
    if type:
        conditions.append(MailingList.type == type)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.offset(skip).limit(limit).order_by(MailingList.created_at.desc())
    
    result = await db.execute(query)
    lists = result.scalars().all()
    return lists


@router.post("/", response_model=ListSchema)
async def create_list(
    list_in: ListCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Create new mailing list"""
    # Check if list with same name already exists
    result = await db.execute(
        select(MailingList).where(MailingList.name == list_in.name)
    )
    existing_list = result.scalar_one_or_none()
    
    if existing_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="List with this name already exists"
        )
    
    # Create list
    list_data = list_in.dict()
    mailing_list = MailingList(**list_data)
    
    db.add(mailing_list)
    await db.commit()
    await db.refresh(mailing_list)
    return mailing_list


@router.get("/simple", response_model=List[ListSimple])
async def read_lists_simple(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get simplified list of all lists for dropdowns"""
    result = await db.execute(
        select(MailingList.id, MailingList.name, MailingList.type)
        .order_by(MailingList.name)
    )
    lists = result.all()
    return [ListSimple(id=l.id, name=l.name, type=l.type) for l in lists]


@router.get("/stats", response_model=ListStats)
async def get_list_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get list statistics"""
    # Total lists
    total_result = await db.execute(select(func.count(MailingList.id)))
    total = total_result.scalar()
    
    # Lists by type
    public_result = await db.execute(
        select(func.count(MailingList.id)).where(MailingList.type == "public")
    )
    public = public_result.scalar()
    
    private_result = await db.execute(
        select(func.count(MailingList.id)).where(MailingList.type == "private")
    )
    private = private_result.scalar()
    
    # Total subscriptions
    subscriptions_result = await db.execute(
        select(func.count(Subscription.id)).where(Subscription.status == "confirmed")
    )
    total_subscriptions = subscriptions_result.scalar()
    
    return ListStats(
        total=total,
        public=public,
        private=private,
        total_subscriptions=total_subscriptions
    )


@router.get("/{list_id}", response_model=ListWithSubscribers)
async def read_list(
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get list by ID with subscriber information"""
    result = await db.execute(
        select(MailingList)
        .options(
            selectinload(MailingList.subscriptions)
            .selectinload(Subscription.subscriber)
        )
        .where(MailingList.id == list_id)
    )
    mailing_list = result.scalar_one_or_none()
    
    if not mailing_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )
    
    return mailing_list


@router.put("/{list_id}", response_model=ListSchema)
async def update_list(
    list_id: int,
    list_in: ListUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update list"""
    result = await db.execute(
        select(MailingList).where(MailingList.id == list_id)
    )
    mailing_list = result.scalar_one_or_none()
    
    if not mailing_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )
    
    # Check if name is being changed and if it conflicts
    if list_in.name and list_in.name != mailing_list.name:
        name_check = await db.execute(
            select(MailingList).where(
                and_(
                    MailingList.name == list_in.name,
                    MailingList.id != list_id
                )
            )
        )
        existing_list = name_check.scalar_one_or_none()
        
        if existing_list:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="List with this name already exists"
            )
    
    # Update fields
    update_data = list_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(mailing_list, field, value)
    
    mailing_list.updated_at = func.now()
    await db.commit()
    await db.refresh(mailing_list)
    return mailing_list


@router.delete("/{list_id}")
async def delete_list(
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Delete list"""
    result = await db.execute(
        select(MailingList).where(MailingList.id == list_id)
    )
    mailing_list = result.scalar_one_or_none()
    
    if not mailing_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )
    
    # Check if list has active campaigns
    from app.models.campaign import Campaign
    campaign_result = await db.execute(
        select(Campaign).where(
            and_(
                Campaign.lists.any(MailingList.id == list_id),
                Campaign.status.in_(["draft", "scheduled", "running"])
            )
        )
    )
    active_campaigns = campaign_result.scalars().all()
    
    if active_campaigns:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete list with active campaigns"
        )
    
    await db.delete(mailing_list)
    await db.commit()
    return {"message": "List deleted successfully"}


@router.get("/{list_id}/subscribers", response_model=List[dict])
async def get_list_subscribers(
    list_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, regex="^(confirmed|unconfirmed|unsubscribed)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get subscribers for a specific list"""
    # Check if list exists
    list_result = await db.execute(
        select(MailingList).where(MailingList.id == list_id)
    )
    mailing_list = list_result.scalar_one_or_none()
    
    if not mailing_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )
    
    # Build query
    query = (
        select(Subscriber, Subscription.status.label("subscription_status"))
        .join(Subscription)
        .where(Subscription.list_id == list_id)
    )
    
    if status:
        query = query.where(Subscription.status == status)
    
    query = query.offset(skip).limit(limit).order_by(Subscription.created_at.desc())
    
    result = await db.execute(query)
    subscribers_with_status = result.all()
    
    return [
        {
            "id": subscriber.id,
            "uuid": str(subscriber.uuid),
            "email": subscriber.email,
            "name": subscriber.name,
            "first_name": subscriber.first_name,
            "last_name": subscriber.last_name,
            "status": subscriber.status,
            "subscription_status": subscription_status,
            "created_at": subscriber.created_at,
            "updated_at": subscriber.updated_at
        }
        for subscriber, subscription_status in subscribers_with_status
    ]


@router.post("/{list_id}/subscribers/{subscriber_id}")
async def add_subscriber_to_list(
    list_id: int,
    subscriber_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Add subscriber to list"""
    # Check if list exists
    list_result = await db.execute(
        select(MailingList).where(MailingList.id == list_id)
    )
    mailing_list = list_result.scalar_one_or_none()
    
    if not mailing_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found"
        )
    
    # Check if subscriber exists
    subscriber_result = await db.execute(
        select(Subscriber).where(Subscriber.id == subscriber_id)
    )
    subscriber = subscriber_result.scalar_one_or_none()
    
    if not subscriber:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscriber not found"
        )
    
    # Check if subscription already exists
    subscription_result = await db.execute(
        select(Subscription).where(
            and_(
                Subscription.subscriber_id == subscriber_id,
                Subscription.list_id == list_id
            )
        )
    )
    existing_subscription = subscription_result.scalar_one_or_none()
    
    if existing_subscription:
        if existing_subscription.status == "unsubscribed":
            existing_subscription.status = "confirmed"
            existing_subscription.confirmed_at = func.now()
            existing_subscription.unsubscribed_at = None
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subscriber is already subscribed to this list"
            )
    else:
        # Create new subscription
        subscription = Subscription(
            subscriber_id=subscriber_id,
            list_id=list_id,
            status="confirmed"
        )
        subscription.confirmed_at = func.now()
        db.add(subscription)
    
    await db.commit()
    return {"message": "Subscriber added to list successfully"}


@router.delete("/{list_id}/subscribers/{subscriber_id}")
async def remove_subscriber_from_list(
    list_id: int,
    subscriber_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Remove subscriber from list"""
    # Find subscription
    result = await db.execute(
        select(Subscription).where(
            and_(
                Subscription.subscriber_id == subscriber_id,
                Subscription.list_id == list_id
            )
        )
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    subscription.unsubscribe()
    await db.commit()
    return {"message": "Subscriber removed from list successfully"}