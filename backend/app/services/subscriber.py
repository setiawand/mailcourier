from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.subscriber import Subscriber
from app.schemas.subscriber import SubscriberCreate, SubscriberUpdate
from app.core.security import get_password_hash, verify_password


class SubscriberService:
    def get(self, db: Session, id: int) -> Optional[Subscriber]:
        return db.query(Subscriber).filter(Subscriber.id == id).first()

    def get_by_email(self, db: Session, *, email: str) -> Optional[Subscriber]:
        return db.query(Subscriber).filter(Subscriber.email == email).first()

    def get_multi(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[Subscriber]:
        return db.query(Subscriber).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: SubscriberCreate) -> Subscriber:
        db_obj = Subscriber(
            email=obj_in.email,
            name=obj_in.name,
            status=obj_in.status,
            attribs=obj_in.attribs or {}
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: Subscriber,
        obj_in: SubscriberUpdate
    ) -> Subscriber:
        if obj_in.email is not None:
            db_obj.email = obj_in.email
        if obj_in.name is not None:
            db_obj.name = obj_in.name
        if obj_in.status is not None:
            db_obj.status = obj_in.status
        if obj_in.attribs is not None:
            db_obj.attribs = obj_in.attribs
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: int) -> Subscriber:
        obj = db.query(Subscriber).get(id)
        db.delete(obj)
        db.commit()
        return obj

    def subscribe_to_list(self, db: Session, *, subscriber_id: int, list_id: int) -> bool:
        # Implementation for subscribing to mailing list
        # This would involve creating a relationship between subscriber and list
        return True

    def unsubscribe_from_list(self, db: Session, *, subscriber_id: int, list_id: int) -> bool:
        # Implementation for unsubscribing from mailing list
        return True


subscriber_service = SubscriberService()