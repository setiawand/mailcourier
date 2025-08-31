from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.subscriber import Subscriber
from app.models.subscription import Subscription
from app.models.list import List as MailingList
from app.schemas.subscriber import (
    Subscriber as SubscriberSchema,
    SubscriberCreate,
    SubscriberUpdate,
    SubscriberWithLists,
    SubscriberImport,
    SubscriberStats
)

router = APIRouter()


@router.get("/", response_model=List[SubscriberSchema])
async def read_subscribers(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search by email or name"),
    status: Optional[str] = Query(None, regex="^(enabled|disabled|blocklisted)$"),
    list_id: Optional[int] = Query(None, description="Filter by list ID"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Retrieve subscribers with optional filtering"""
    query = select(Subscriber)
    
    # Apply filters
    conditions = []
    
    if search:
        search_term = f"%{search}%"
        conditions.append(
            or_(
                Subscriber.email.ilike(search_term),
                Subscriber.name.ilike(search_term),
                Subscriber.first_name.ilike(search_term),
                Subscriber.last_name.ilike(search_term)
            )
        )
    
    if status:
        conditions.append(Subscriber.status == status)
    
    if list_id:
        # Join with subscriptions to filter by list
        query = query.join(Subscription).where(Subscription.list_id == list_id)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.offset(skip).limit(limit).order_by(Subscriber.created_at.desc())
    
    result = await db.execute(query)
    subscribers = result.scalars().all()
    return subscribers


@router.post("/", response_model=SubscriberSchema)
async def create_subscriber(
    subscriber_in: SubscriberCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Create new subscriber"""
    # Check if subscriber already exists
    result = await db.execute(
        select(Subscriber).where(Subscriber.email == subscriber_in.email)
    )
    existing_subscriber = result.scalar_one_or_none()
    
    if existing_subscriber:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subscriber with this email already exists"
        )
    
    # Create subscriber
    subscriber_data = subscriber_in.dict(exclude={"lists"})
    subscriber = Subscriber(**subscriber_data)
    
    db.add(subscriber)
    await db.commit()
    await db.refresh(subscriber)
    
    # Subscribe to lists if provided
    if subscriber_in.lists:
        for list_id in subscriber_in.lists:
            # Check if list exists
            list_result = await db.execute(
                select(MailingList).where(MailingList.id == list_id)
            )
            mailing_list = list_result.scalar_one_or_none()
            
            if mailing_list:
                subscription = Subscription(
                    subscriber_id=subscriber.id,
                    list_id=list_id,
                    status="confirmed" if not subscriber.preconfirm_subscriptions else "unconfirmed"
                )
                db.add(subscription)
        
        await db.commit()
    
    return subscriber


@router.get("/stats", response_model=SubscriberStats)
async def get_subscriber_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get subscriber statistics"""
    # Total subscribers
    total_result = await db.execute(select(func.count(Subscriber.id)))
    total = total_result.scalar()
    
    # Subscribers by status
    enabled_result = await db.execute(
        select(func.count(Subscriber.id)).where(Subscriber.status == "enabled")
    )
    enabled = enabled_result.scalar()
    
    disabled_result = await db.execute(
        select(func.count(Subscriber.id)).where(Subscriber.status == "disabled")
    )
    disabled = disabled_result.scalar()
    
    blocklisted_result = await db.execute(
        select(func.count(Subscriber.id)).where(Subscriber.status == "blocklisted")
    )
    blocklisted = blocklisted_result.scalar()
    
    return SubscriberStats(
        total=total,
        enabled=enabled,
        disabled=disabled,
        blocklisted=blocklisted
    )


@router.get("/{subscriber_id}", response_model=SubscriberWithLists)
async def read_subscriber(
    subscriber_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get subscriber by ID with associated lists"""
    result = await db.execute(
        select(Subscriber)
        .options(selectinload(Subscriber.subscriptions).selectinload(Subscription.list))
        .where(Subscriber.id == subscriber_id)
    )
    subscriber = result.scalar_one_or_none()
    
    if not subscriber:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscriber not found"
        )
    
    return subscriber


@router.put("/{subscriber_id}", response_model=SubscriberSchema)
async def update_subscriber(
    subscriber_id: int,
    subscriber_in: SubscriberUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update subscriber"""
    result = await db.execute(
        select(Subscriber).where(Subscriber.id == subscriber_id)
    )
    subscriber = result.scalar_one_or_none()
    
    if not subscriber:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscriber not found"
        )
    
    # Update fields
    update_data = subscriber_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subscriber, field, value)
    
    subscriber.updated_at = func.now()
    await db.commit()
    await db.refresh(subscriber)
    return subscriber


@router.delete("/{subscriber_id}")
async def delete_subscriber(
    subscriber_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Delete subscriber"""
    result = await db.execute(
        select(Subscriber).where(Subscriber.id == subscriber_id)
    )
    subscriber = result.scalar_one_or_none()
    
    if not subscriber:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscriber not found"
        )
    
    await db.delete(subscriber)
    await db.commit()
    return {"message": "Subscriber deleted successfully"}


@router.post("/import", response_model=dict)
async def import_subscribers(
    import_data: SubscriberImport,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Bulk import subscribers"""
    created_count = 0
    updated_count = 0
    errors = []
    
    for idx, subscriber_data in enumerate(import_data.subscribers):
        try:
            # Check if subscriber exists
            result = await db.execute(
                select(Subscriber).where(Subscriber.email == subscriber_data.email)
            )
            existing_subscriber = result.scalar_one_or_none()
            
            if existing_subscriber:
                if import_data.overwrite:
                    # Update existing subscriber
                    update_data = subscriber_data.dict(exclude={"lists"})
                    for field, value in update_data.items():
                        if value is not None:
                            setattr(existing_subscriber, field, value)
                    existing_subscriber.updated_at = func.now()
                    updated_count += 1
                else:
                    errors.append(f"Row {idx + 1}: Email {subscriber_data.email} already exists")
                    continue
            else:
                # Create new subscriber
                subscriber_dict = subscriber_data.dict(exclude={"lists"})
                subscriber = Subscriber(**subscriber_dict)
                db.add(subscriber)
                await db.flush()  # Get the ID
                
                # Subscribe to lists
                if subscriber_data.lists:
                    for list_id in subscriber_data.lists:
                        subscription = Subscription(
                            subscriber_id=subscriber.id,
                            list_id=list_id,
                            status="confirmed" if not subscriber.preconfirm_subscriptions else "unconfirmed"
                        )
                        db.add(subscription)
                
                created_count += 1
        
        except Exception as e:
            errors.append(f"Row {idx + 1}: {str(e)}")
    
    await db.commit()
    
    return {
        "message": "Import completed",
        "created": created_count,
        "updated": updated_count,
        "errors": errors
    }


@router.post("/{subscriber_id}/subscribe/{list_id}")
async def subscribe_to_list(
    subscriber_id: int,
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Subscribe subscriber to a list"""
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
    return {"message": "Subscriber subscribed to list successfully"}


@router.delete("/{subscriber_id}/unsubscribe/{list_id}")
async def unsubscribe_from_list(
    subscriber_id: int,
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Unsubscribe subscriber from a list"""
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
    return {"message": "Subscriber unsubscribed from list successfully"}