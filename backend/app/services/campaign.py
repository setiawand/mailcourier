from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.campaign import Campaign
from app.schemas.campaign import CampaignCreate, CampaignUpdate


class CampaignService:
    def get(self, db: Session, id: int) -> Optional[Campaign]:
        return db.query(Campaign).filter(Campaign.id == id).first()

    def get_by_name(self, db: Session, *, name: str) -> Optional[Campaign]:
        return db.query(Campaign).filter(Campaign.name == name).first()

    def get_multi(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[Campaign]:
        return db.query(Campaign).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: CampaignCreate) -> Campaign:
        db_obj = Campaign(
            name=obj_in.name,
            subject=obj_in.subject,
            from_email=obj_in.from_email,
            body=obj_in.body,
            content_type=obj_in.content_type,
            status=obj_in.status or "draft",
            tags=obj_in.tags or [],
            headers=obj_in.headers or {},
            template_id=obj_in.template_id
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: Campaign,
        obj_in: CampaignUpdate
    ) -> Campaign:
        if obj_in.name is not None:
            db_obj.name = obj_in.name
        if obj_in.subject is not None:
            db_obj.subject = obj_in.subject
        if obj_in.from_email is not None:
            db_obj.from_email = obj_in.from_email
        if obj_in.body is not None:
            db_obj.body = obj_in.body
        if obj_in.content_type is not None:
            db_obj.content_type = obj_in.content_type
        if obj_in.status is not None:
            db_obj.status = obj_in.status
        if obj_in.tags is not None:
            db_obj.tags = obj_in.tags
        if obj_in.headers is not None:
            db_obj.headers = obj_in.headers
        if obj_in.template_id is not None:
            db_obj.template_id = obj_in.template_id
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: int) -> Campaign:
        obj = db.query(Campaign).get(id)
        db.delete(obj)
        db.commit()
        return obj


campaign_service = CampaignService()