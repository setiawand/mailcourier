from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.list import MailingList, MailingListCreate, MailingListUpdate
from app.schemas.user import User
from app.services import list_service, user_service

router = APIRouter()

@router.get("/", response_model=List[MailingList])
def read_lists(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Retrieve mailing lists.
    """
    lists = list_service.get_multi(db, skip=skip, limit=limit)
    return lists

@router.post("/", response_model=MailingList)
def create_list(
    *,
    db: Session = Depends(get_db),
    list_in: MailingListCreate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Create new mailing list.
    """
    mailing_list = list_service.create(db, obj_in=list_in)
    return mailing_list

@router.put("/{list_id}", response_model=MailingList)
def update_list(
    *,
    db: Session = Depends(get_db),
    list_id: int,
    list_in: MailingListUpdate,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Update a mailing list.
    """
    mailing_list = list_service.get(db, id=list_id)
    if not mailing_list:
        raise HTTPException(status_code=404, detail="Mailing list not found")
    mailing_list = list_service.update(db, db_obj=mailing_list, obj_in=list_in)
    return mailing_list

@router.get("/{list_id}", response_model=MailingList)
def read_list(
    *,
    db: Session = Depends(get_db),
    list_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Get mailing list by ID.
    """
    mailing_list = list_service.get(db, id=list_id)
    if not mailing_list:
        raise HTTPException(status_code=404, detail="Mailing list not found")
    return mailing_list

@router.delete("/{list_id}")
def delete_list(
    *,
    db: Session = Depends(get_db),
    list_id: int,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Delete a mailing list.
    """
    mailing_list = list_service.get(db, id=list_id)
    if not mailing_list:
        raise HTTPException(status_code=404, detail="Mailing list not found")
    mailing_list = list_service.remove(db, id=list_id)
    return {"message": "Mailing list deleted successfully"}

@router.get("/{list_id}/subscribers")
def get_list_subscribers(
    *,
    db: Session = Depends(get_db),
    list_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(user_service.get_current_active_user),
) -> Any:
    """
    Get subscribers of a mailing list.
    """
    mailing_list = list_service.get(db, id=list_id)
    if not mailing_list:
        raise HTTPException(status_code=404, detail="Mailing list not found")
    
    subscribers = list_service.get_list_subscribers(db, list_id=list_id, skip=skip, limit=limit)
    return subscribers