from typing import List, Optional, Dict, Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, text
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.list import List as MailingList
from app.models.subscription import Subscription
from app.models.subscriber import Subscriber
from app.schemas.list import ListCreate, ListUpdate


class CRUDList(CRUDBase[MailingList, ListCreate, ListUpdate]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[MailingList]:
        """Get list by name"""
        result = await db.execute(
            select(self.model).where(self.model.name == name)
        )
        return result.scalar_one_or_none()
    
    async def get_by_uuid(self, db: AsyncSession, *, uuid: str) -> Optional[MailingList]:
        """Get list by UUID"""
        result = await db.execute(
            select(self.model).where(self.model.uuid == uuid)
        )
        return result.scalar_one_or_none()
    
    async def get_with_subscribers(
        self, 
        db: AsyncSession, 
        *, 
        list_id: int
    ) -> Optional[MailingList]:
        """Get list with subscribers"""
        result = await db.execute(
            select(self.model)
            .options(
                selectinload(self.model.subscriptions)
                .selectinload(Subscription.subscriber)
            )
            .where(self.model.id == list_id)
        )
        return result.scalar_one_or_none()
    
    async def get_multi_with_filters(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        list_type: Optional[str] = None,
        order_by: str = "created_at",
        order_dir: str = "desc"
    ) -> List[MailingList]:
        """Get lists with filters"""
        query = select(self.model)
        
        # Apply filters
        conditions = []
        
        if search:
            search_term = f"%{search}%"
            conditions.append(
                or_(
                    self.model.name.ilike(search_term),
                    self.model.description.ilike(search_term)
                )
            )
        
        if list_type:
            conditions.append(self.model.type == list_type)
        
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
    
    async def create_with_uuid(self, db: AsyncSession, *, obj_in: ListCreate) -> MailingList:
        """Create list with auto-generated UUID"""
        obj_in_data = obj_in.model_dump()
        obj_in_data["uuid"] = uuid4()
        
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_public_lists(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[MailingList]:
        """Get public lists for subscription page"""
        result = await db.execute(
            select(self.model)
            .where(self.model.type == "public")
            .order_by(self.model.name.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_simple_lists(self, db: AsyncSession) -> List[MailingList]:
        """Get simplified list data for dropdowns"""
        result = await db.execute(
            select(self.model.id, self.model.name, self.model.type)
            .order_by(self.model.name.asc())
        )
        return result.all()
    
    async def get_stats(self, db: AsyncSession) -> Dict[str, int]:
        """Get list statistics"""
        # Total lists
        total_result = await db.execute(
            select(func.count(self.model.id))
        )
        total = total_result.scalar() or 0
        
        # Public lists
        public_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.type == "public")
        )
        public = public_result.scalar() or 0
        
        # Private lists
        private_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.type == "private")
        )
        private = private_result.scalar() or 0
        
        # Total subscriptions
        subscriptions_result = await db.execute(
            select(func.count(Subscription.id))
            .where(Subscription.status == "confirmed")
        )
        total_subscriptions = subscriptions_result.scalar() or 0
        
        return {
            'total': total,
            'public': public,
            'private': private,
            'total_subscriptions': total_subscriptions
        }
    
    async def get_subscriber_count(
        self, 
        db: AsyncSession, 
        *, 
        list_id: int, 
        status: str = "confirmed"
    ) -> int:
        """Get subscriber count for a list"""
        result = await db.execute(
            select(func.count(Subscription.id))
            .where(
                and_(
                    Subscription.list_id == list_id,
                    Subscription.status == status
                )
            )
        )
        return result.scalar() or 0
    
    async def add_subscriber(
        self, 
        db: AsyncSession, 
        *, 
        list_id: int, 
        subscriber_id: int,
        status: str = "confirmed"
    ) -> bool:
        """Add subscriber to list"""
        try:
            # Check if subscription already exists
            existing = await db.execute(
                select(Subscription).where(
                    and_(
                        Subscription.list_id == list_id,
                        Subscription.subscriber_id == subscriber_id
                    )
                )
            )
            subscription = existing.scalar_one_or_none()
            
            if subscription:
                # Reactivate if unsubscribed
                if subscription.status == "unsubscribed":
                    subscription.status = status
                    subscription.subscribed_at = func.now()
                    subscription.unsubscribed_at = None
                return True
            else:
                # Create new subscription
                subscription = Subscription(
                    list_id=list_id,
                    subscriber_id=subscriber_id,
                    status=status
                )
                db.add(subscription)
            
            await db.commit()
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def remove_subscriber(
        self, 
        db: AsyncSession, 
        *, 
        list_id: int, 
        subscriber_id: int
    ) -> bool:
        """Remove subscriber from list"""
        try:
            result = await db.execute(
                select(Subscription).where(
                    and_(
                        Subscription.list_id == list_id,
                        Subscription.subscriber_id == subscriber_id
                    )
                )
            )
            subscription = result.scalar_one_or_none()
            
            if subscription:
                await db.delete(subscription)
                await db.commit()
                return True
            
            return False
            
        except Exception:
            await db.rollback()
            return False
    
    async def get_subscribers(
        self,
        db: AsyncSession,
        *,
        list_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Subscriber]:
        """Get subscribers for a list"""
        query = (
            select(Subscriber)
            .join(Subscription)
            .where(Subscription.list_id == list_id)
        )
        
        if status:
            query = query.where(Subscription.status == status)
        
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def search_lists(
        self,
        db: AsyncSession,
        *,
        query: str,
        limit: int = 10
    ) -> List[MailingList]:
        """Search lists by name or description"""
        search_term = f"%{query}%"
        
        result = await db.execute(
            select(self.model)
            .where(
                or_(
                    self.model.name.ilike(search_term),
                    self.model.description.ilike(search_term)
                )
            )
            .limit(limit)
        )
        
        return result.scalars().all()
    
    async def check_name_exists(
        self, 
        db: AsyncSession, 
        *, 
        name: str, 
        exclude_id: Optional[int] = None
    ) -> bool:
        """Check if list name already exists"""
        query = select(self.model.id).where(self.model.name == name)
        
        if exclude_id:
            query = query.where(self.model.id != exclude_id)
        
        result = await db.execute(query)
        return result.scalar_one_or_none() is not None
    
    async def get_list_with_stats(
        self, 
        db: AsyncSession, 
        *, 
        list_id: int
    ) -> Optional[Dict[str, Any]]:
        """Get list with subscription statistics"""
        # Get list
        list_obj = await self.get(db, id=list_id)
        if not list_obj:
            return None
        
        # Get subscription counts by status
        confirmed_count = await db.execute(
            select(func.count(Subscription.id))
            .where(
                and_(
                    Subscription.list_id == list_id,
                    Subscription.status == "confirmed"
                )
            )
        )
        
        unsubscribed_count = await db.execute(
            select(func.count(Subscription.id))
            .where(
                and_(
                    Subscription.list_id == list_id,
                    Subscription.status == "unsubscribed"
                )
            )
        )
        
        pending_count = await db.execute(
            select(func.count(Subscription.id))
            .where(
                and_(
                    Subscription.list_id == list_id,
                    Subscription.status == "pending"
                )
            )
        )
        
        return {
            'id': list_obj.id,
            'uuid': str(list_obj.uuid),
            'name': list_obj.name,
            'description': list_obj.description,
            'type': list_obj.type,
            'optin': list_obj.optin,
            'tags': list_obj.tags,
            'created_at': list_obj.created_at,
            'updated_at': list_obj.updated_at,
            'stats': {
                'confirmed': confirmed_count.scalar() or 0,
                'unsubscribed': unsubscribed_count.scalar() or 0,
                'pending': pending_count.scalar() or 0,
                'total': (confirmed_count.scalar() or 0) + (unsubscribed_count.scalar() or 0) + (pending_count.scalar() or 0)
            }
        }
    
    async def can_delete(self, db: AsyncSession, *, list_id: int) -> bool:
        """Check if list can be deleted (no active campaigns)"""
        from app.models.campaign import Campaign
        from app.models.campaign_list import campaign_list_table
        
        # Check for active campaigns using this list
        result = await db.execute(
            select(func.count(Campaign.id))
            .select_from(Campaign.join(campaign_list_table))
            .where(
                and_(
                    campaign_list_table.c.list_id == list_id,
                    Campaign.status.in_(["draft", "running", "paused"])
                )
            )
        )
        
        active_campaigns = result.scalar() or 0
        return active_campaigns == 0


mailing_list = CRUDList(MailingList)