from typing import List, Optional, Dict, Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, text
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.campaign import Campaign
from app.models.list import List as MailingList
from app.models.template import Template
from app.models.campaign_view import CampaignView
from app.schemas.campaign import CampaignCreate, CampaignUpdate


class CRUDCampaign(CRUDBase[Campaign, CampaignCreate, CampaignUpdate]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[Campaign]:
        """Get campaign by name"""
        result = await db.execute(
            select(self.model).where(self.model.name == name)
        )
        return result.scalar_one_or_none()
    
    async def get_by_uuid(self, db: AsyncSession, *, uuid: str) -> Optional[Campaign]:
        """Get campaign by UUID"""
        result = await db.execute(
            select(self.model).where(self.model.uuid == uuid)
        )
        return result.scalar_one_or_none()
    
    async def get_with_lists(
        self, 
        db: AsyncSession, 
        *, 
        campaign_id: int
    ) -> Optional[Campaign]:
        """Get campaign with associated lists"""
        result = await db.execute(
            select(self.model)
            .options(
                selectinload(self.model.lists),
                selectinload(self.model.template)
            )
            .where(self.model.id == campaign_id)
        )
        return result.scalar_one_or_none()
    
    async def get_multi_with_filters(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        status: Optional[str] = None,
        campaign_type: Optional[str] = None,
        order_by: str = "created_at",
        order_dir: str = "desc"
    ) -> List[Campaign]:
        """Get campaigns with filters"""
        query = select(self.model)
        
        # Apply filters
        conditions = []
        
        if search:
            search_term = f"%{search}%"
            conditions.append(
                or_(
                    self.model.name.ilike(search_term),
                    self.model.subject.ilike(search_term)
                )
            )
        
        if status:
            conditions.append(self.model.status == status)
        
        if campaign_type:
            conditions.append(self.model.type == campaign_type)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Apply ordering
        if hasattr(self.model, order_by):
            order_column = getattr(self.model, order_by)
            if order_dir.lower() == "desc":
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column.asc())
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def create_with_uuid(self, db: AsyncSession, *, obj_in: CampaignCreate) -> Campaign:
        """Create campaign with auto-generated UUID"""
        obj_in_data = obj_in.model_dump(exclude={'list_ids'})
        obj_in_data["uuid"] = uuid4()
        
        # Create campaign
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.flush()  # Get the ID without committing
        
        # Add lists if provided
        if obj_in.list_ids:
            lists_result = await db.execute(
                select(MailingList).where(MailingList.id.in_(obj_in.list_ids))
            )
            lists = lists_result.scalars().all()
            db_obj.lists = lists
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update_with_lists(
        self, 
        db: AsyncSession, 
        *, 
        db_obj: Campaign, 
        obj_in: CampaignUpdate
    ) -> Campaign:
        """Update campaign including lists"""
        obj_data = obj_in.model_dump(exclude_unset=True, exclude={'list_ids'})
        
        # Update campaign fields
        for field, value in obj_data.items():
            setattr(db_obj, field, value)
        
        # Update lists if provided
        if obj_in.list_ids is not None:
            lists_result = await db.execute(
                select(MailingList).where(MailingList.id.in_(obj_in.list_ids))
            )
            lists = lists_result.scalars().all()
            db_obj.lists = lists
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_stats(self, db: AsyncSession) -> Dict[str, int]:
        """Get campaign statistics"""
        # Total campaigns
        total_result = await db.execute(
            select(func.count(self.model.id))
        )
        total = total_result.scalar() or 0
        
        # Draft campaigns
        draft_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.status == "draft")
        )
        draft = draft_result.scalar() or 0
        
        # Running campaigns
        running_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.status == "running")
        )
        running = running_result.scalar() or 0
        
        # Finished campaigns
        finished_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.status == "finished")
        )
        finished = finished_result.scalar() or 0
        
        # Total sent emails
        sent_result = await db.execute(
            select(func.sum(self.model.sent))
            .where(self.model.sent.isnot(None))
        )
        total_sent = sent_result.scalar() or 0
        
        return {
            'total': total,
            'draft': draft,
            'running': running,
            'finished': finished,
            'total_sent': total_sent
        }
    
    async def check_name_exists(
        self, 
        db: AsyncSession, 
        *, 
        name: str, 
        exclude_id: Optional[int] = None
    ) -> bool:
        """Check if campaign name already exists"""
        query = select(self.model.id).where(self.model.name == name)
        
        if exclude_id:
            query = query.where(self.model.id != exclude_id)
        
        result = await db.execute(query)
        return result.scalar_one_or_none() is not None
    
    async def can_start(self, db: AsyncSession, *, campaign_id: int) -> bool:
        """Check if campaign can be started"""
        campaign = await self.get_with_lists(db, campaign_id=campaign_id)
        
        if not campaign:
            return False
        
        # Must be in draft or paused status
        if campaign.status not in ["draft", "paused"]:
            return False
        
        # Must have subject and body
        if not campaign.subject or not campaign.body:
            return False
        
        # Must have at least one list
        if not campaign.lists:
            return False
        
        return True
    
    async def can_update(self, db: AsyncSession, *, campaign_id: int) -> bool:
        """Check if campaign can be updated"""
        campaign = await self.get(db, id=campaign_id)
        
        if not campaign:
            return False
        
        # Can only update draft, paused, or finished campaigns
        return campaign.status in ["draft", "paused", "finished"]
    
    async def can_delete(self, db: AsyncSession, *, campaign_id: int) -> bool:
        """Check if campaign can be deleted"""
        campaign = await self.get(db, id=campaign_id)
        
        if not campaign:
            return False
        
        # Can only delete draft, finished, or cancelled campaigns
        return campaign.status in ["draft", "finished", "cancelled"]
    
    async def start_campaign(self, db: AsyncSession, *, campaign_id: int) -> bool:
        """Start a campaign"""
        try:
            campaign = await self.get(db, id=campaign_id)
            
            if not campaign or not await self.can_start(db, campaign_id=campaign_id):
                return False
            
            campaign.start()
            await db.commit()
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def pause_campaign(self, db: AsyncSession, *, campaign_id: int) -> bool:
        """Pause a running campaign"""
        try:
            campaign = await self.get(db, id=campaign_id)
            
            if not campaign or campaign.status != "running":
                return False
            
            campaign.pause()
            await db.commit()
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def cancel_campaign(self, db: AsyncSession, *, campaign_id: int) -> bool:
        """Cancel a campaign"""
        try:
            campaign = await self.get(db, id=campaign_id)
            
            if not campaign or campaign.status in ["finished", "cancelled"]:
                return False
            
            campaign.cancel()
            await db.commit()
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def get_campaign_views(
        self, 
        db: AsyncSession, 
        *, 
        campaign_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[CampaignView]:
        """Get campaign view records"""
        result = await db.execute(
            select(CampaignView)
            .options(selectinload(CampaignView.subscriber))
            .where(CampaignView.campaign_id == campaign_id)
            .order_by(CampaignView.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_campaign_analytics(
        self, 
        db: AsyncSession, 
        *, 
        campaign_id: int
    ) -> Dict[str, Any]:
        """Get detailed campaign analytics"""
        campaign = await self.get(db, id=campaign_id)
        
        if not campaign:
            return {}
        
        # Get view count
        views_result = await db.execute(
            select(func.count(CampaignView.id))
            .where(CampaignView.campaign_id == campaign_id)
        )
        views = views_result.scalar() or 0
        
        # Calculate rates
        open_rate = 0.0
        if campaign.sent and campaign.sent > 0:
            open_rate = (views / campaign.sent) * 100
        
        delivery_rate = 0.0
        if campaign.to_send and campaign.to_send > 0:
            delivered = (campaign.sent or 0)
            delivery_rate = (delivered / campaign.to_send) * 100
        
        return {
            'campaign_id': campaign.id,
            'name': campaign.name,
            'status': campaign.status,
            'type': campaign.type,
            'to_send': campaign.to_send or 0,
            'sent': campaign.sent or 0,
            'failed': campaign.failed or 0,
            'views': views,
            'open_rate': round(open_rate, 2),
            'delivery_rate': round(delivery_rate, 2),
            'started_at': campaign.started_at,
            'finished_at': campaign.finished_at,
            'created_at': campaign.created_at,
            'updated_at': campaign.updated_at
        }
    
    async def search_campaigns(
        self,
        db: AsyncSession,
        *,
        query: str,
        limit: int = 10
    ) -> List[Campaign]:
        """Search campaigns by name or subject"""
        search_term = f"%{query}%"
        
        result = await db.execute(
            select(self.model)
            .where(
                or_(
                    self.model.name.ilike(search_term),
                    self.model.subject.ilike(search_term)
                )
            )
            .limit(limit)
        )
        
        return result.scalars().all()
    
    async def get_recent_campaigns(
        self, 
        db: AsyncSession, 
        *, 
        limit: int = 5
    ) -> List[Campaign]:
        """Get recent campaigns"""
        result = await db.execute(
            select(self.model)
            .order_by(self.model.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    async def duplicate_campaign(
        self, 
        db: AsyncSession, 
        *, 
        campaign_id: int, 
        new_name: str
    ) -> Optional[Campaign]:
        """Duplicate an existing campaign"""
        try:
            # Get original campaign with lists
            original = await self.get_with_lists(db, campaign_id=campaign_id)
            
            if not original:
                return None
            
            # Create new campaign data
            campaign_data = {
                'name': new_name,
                'subject': f"Copy of {original.subject}",
                'body': original.body,
                'from_email': original.from_email,
                'from_name': original.from_name,
                'reply_to': original.reply_to,
                'type': original.type,
                'template_id': original.template_id,
                'tags': original.tags,
                'uuid': uuid4(),
                'status': 'draft'
            }
            
            # Create new campaign
            new_campaign = self.model(**campaign_data)
            db.add(new_campaign)
            await db.flush()
            
            # Copy lists
            if original.lists:
                new_campaign.lists = original.lists
            
            await db.commit()
            await db.refresh(new_campaign)
            
            return new_campaign
            
        except Exception:
            await db.rollback()
            return None


campaign = CRUDCampaign(Campaign)