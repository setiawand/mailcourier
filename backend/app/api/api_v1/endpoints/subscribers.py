from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.subscriber import Subscriber, SubscriberCreate, SubscriberUpdate
from app.schemas.user import User
from app.services import subscriber_service, user_service

router = APIRouter()

@router.get("/", response_model=List[Subscriber])
def read_subscribers(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Retrieve subscribers.
    """
    subscribers = subscriber_service.get_multi(db, skip=skip, limit=limit)
    return subscribers

@router.post("/", response_model=Subscriber)
def create_subscriber(
    *,
    db: Session = Depends(get_db),
    subscriber_in: SubscriberCreate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Create new subscriber.
    """
    # Check if subscriber already exists
    existing_subscriber = subscriber_service.get_by_email(db, email=subscriber_in.email)
    if existing_subscriber:
        raise HTTPException(
            status_code=400,
            detail="Subscriber with this email already exists"
        )
    
    subscriber = subscriber_service.create(db, obj_in=subscriber_in)
    return subscriber

@router.put("/{subscriber_id}", response_model=Subscriber)
def update_subscriber(
    *,
    db: Session = Depends(get_db),
    subscriber_id: int,
    subscriber_in: SubscriberUpdate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Update a subscriber.
    """
    subscriber = subscriber_service.get(db, id=subscriber_id)
    if not subscriber:
        raise HTTPException(status_code=404, detail="Subscriber not found")
    subscriber = subscriber_service.update(db, db_obj=subscriber, obj_in=subscriber_in)
    return subscriber

@router.get("/{subscriber_id}", response_model=Subscriber)
def read_subscriber(
    *,
    db: Session = Depends(get_db),
    subscriber_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Get subscriber by ID.
    """
    subscriber = subscriber_service.get(db, id=subscriber_id)
    if not subscriber:
        raise HTTPException(status_code=404, detail="Subscriber not found")
    return subscriber

@router.delete("/{subscriber_id}")
def delete_subscriber(
    *,
    db: Session = Depends(get_db),
    subscriber_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Delete a subscriber.
    """
    subscriber = subscriber_service.get(db, id=subscriber_id)
    if not subscriber:
        raise HTTPException(status_code=404, detail="Subscriber not found")
    subscriber = subscriber_service.remove(db, id=subscriber_id)
    return {"message": "Subscriber deleted successfully"}

@router.post("/{subscriber_id}/subscribe/{list_id}")
def subscribe_to_list(
    *,
    db: Session = Depends(get_db),
    subscriber_id: int,
    list_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Subscribe a subscriber to a mailing list.
    """
    result = subscriber_service.subscribe_to_list(db, subscriber_id=subscriber_id, list_id=list_id)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to subscribe to list")
    return {"message": "Successfully subscribed to list"}

@router.post("/{subscriber_id}/unsubscribe/{list_id}")
def unsubscribe_from_list(
    *,
    db: Session = Depends(get_db),
    subscriber_id: int,
    list_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Unsubscribe a subscriber from a mailing list.
    """
    result = subscriber_service.unsubscribe_from_list(db, subscriber_id=subscriber_id, list_id=list_id)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to unsubscribe from list")
    return {"message": "Successfully unsubscribed from list"}

@router.get("/search/")
def search_subscribers(
    *,
    db: Session = Depends(get_db),
    query: str,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Search subscribers by email or name.
    """
    subscribers = subscriber_service.search_subscribers(db, query=query, skip=skip, limit=limit)
    return subscribers