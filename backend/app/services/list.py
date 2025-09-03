from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.mailing_list import MailingList
from app.schemas.list import MailingListCreate, MailingListUpdate


class ListService:
    def get(self, db: Session, id: int) -> Optional[MailingList]:
        return db.query(MailingList).filter(MailingList.id == id).first()

    def get_by_name(self, db: Session, *, name: str) -> Optional[MailingList]:
        return db.query(MailingList).filter(MailingList.name == name).first()

    def get_multi(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[MailingList]:
        return db.query(MailingList).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: MailingListCreate) -> MailingList:
        db_obj = MailingList(
            name=obj_in.name,
            type=obj_in.type,
            optin=obj_in.optin,
            tags=obj_in.tags or [],
            description=obj_in.description
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: MailingList,
        obj_in: MailingListUpdate
    ) -> MailingList:
        if obj_in.name is not None:
            db_obj.name = obj_in.name
        if obj_in.type is not None:
            db_obj.type = obj_in.type
        if obj_in.optin is not None:
            db_obj.optin = obj_in.optin
        if obj_in.tags is not None:
            db_obj.tags = obj_in.tags
        if obj_in.description is not None:
            db_obj.description = obj_in.description
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: int) -> MailingList:
        obj = db.query(MailingList).get(id)
        db.delete(obj)
        db.commit()
        return obj


list_service = ListService()