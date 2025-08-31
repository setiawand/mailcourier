from typing import List, Optional, Dict, Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, text
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.subscriber import Subscriber
from app.models.subscription import Subscription
from app.models.list import List as MailingList
from app.schemas.subscriber import SubscriberCreate, SubscriberUpdate


class CRUDSubscriber(CRUDBase[Subscriber, SubscriberCreate, SubscriberUpdate]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[Subscriber]:
        """Get subscriber by email"""
        result = await db.execute(
            select(self.model).where(self.model.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_by_uuid(self, db: AsyncSession, *, uuid: str) -> Optional[Subscriber]:
        """Get subscriber by UUID"""
        result = await db.execute(
            select(self.model).where(self.model.uuid == uuid)
        )
        return result.scalar_one_or_none()
    
    async def get_with_lists(
        self, 
        db: AsyncSession, 
        *, 
        subscriber_id: int
    ) -> Optional[Subscriber]:
        """Get subscriber with their subscribed lists"""
        result = await db.execute(
            select(self.model)
            .options(selectinload(self.model.subscriptions).selectinload(Subscription.list))
            .where(self.model.id == subscriber_id)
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
        list_id: Optional[int] = None,
        order_by: str = "created_at",
        order_dir: str = "desc"
    ) -> List[Subscriber]:
        """Get subscribers with filters"""
        query = select(self.model)
        
        # Apply filters
        conditions = []
        
        if search:
            search_term = f"%{search}%"
            conditions.append(
                or_(
                    self.model.email.ilike(search_term),
                    self.model.name.ilike(search_term),
                    self.model.first_name.ilike(search_term),
                    self.model.last_name.ilike(search_term)
                )
            )
        
        if status:
            conditions.append(self.model.status == status)
        
        if list_id:
            query = query.join(Subscription).where(Subscription.list_id == list_id)
        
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
    
    async def create_with_uuid(self, db: AsyncSession, *, obj_in: SubscriberCreate) -> Subscriber:
        """Create subscriber with auto-generated UUID"""
        obj_in_data = obj_in.model_dump()
        obj_in_data["uuid"] = uuid4()
        
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def create_bulk(
        self, 
        db: AsyncSession, 
        *, 
        subscribers_data: List[Dict[str, Any]],
        overwrite: bool = False
    ) -> Dict[str, Any]:
        """Bulk create subscribers"""
        created = 0
        updated = 0
        errors = []
        
        for data in subscribers_data:
            try:
                email = data.get('email')
                if not email:
                    errors.append({'data': data, 'error': 'Email is required'})
                    continue
                
                # Check if subscriber exists
                existing = await self.get_by_email(db, email=email)
                
                if existing:
                    if overwrite:
                        # Update existing subscriber
                        update_data = {k: v for k, v in data.items() if k != 'email'}
                        await self.update(db, db_obj=existing, obj_in=update_data)
                        updated += 1
                    else:
                        errors.append({
                            'data': data, 
                            'error': f'Subscriber with email {email} already exists'
                        })
                else:
                    # Create new subscriber
                    data['uuid'] = uuid4()
                    db_obj = self.model(**data)
                    db.add(db_obj)
                    created += 1
                
            except Exception as e:
                errors.append({'data': data, 'error': str(e)})
        
        try:
            await db.commit()
        except Exception as e:
            await db.rollback()
            return {
                'created': 0,
                'updated': 0,
                'errors': [{'error': f'Database commit failed: {str(e)}'}]
            }
        
        return {
            'created': created,
            'updated': updated,
            'errors': errors
        }
    
    async def subscribe_to_list(
        self, 
        db: AsyncSession, 
        *, 
        subscriber_id: int, 
        list_id: int,
        status: str = "confirmed"
    ) -> bool:
        """Subscribe user to a mailing list"""
        try:
            # Check if subscription already exists
            existing = await db.execute(
                select(Subscription).where(
                    and_(
                        Subscription.subscriber_id == subscriber_id,
                        Subscription.list_id == list_id
                    )
                )
            )
            subscription = existing.scalar_one_or_none()
            
            if subscription:
                # Update existing subscription
                subscription.status = status
                subscription.subscribed_at = func.now()
            else:
                # Create new subscription
                subscription = Subscription(
                    subscriber_id=subscriber_id,
                    list_id=list_id,
                    status=status
                )
                db.add(subscription)
            
            await db.commit()
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def unsubscribe_from_list(
        self, 
        db: AsyncSession, 
        *, 
        subscriber_id: int, 
        list_id: int
    ) -> bool:
        """Unsubscribe user from a mailing list"""
        try:
            result = await db.execute(
                select(Subscription).where(
                    and_(
                        Subscription.subscriber_id == subscriber_id,
                        Subscription.list_id == list_id
                    )
                )
            )
            subscription = result.scalar_one_or_none()
            
            if subscription:
                subscription.status = "unsubscribed"
                subscription.unsubscribed_at = func.now()
                await db.commit()
                return True
            
            return False
            
        except Exception:
            await db.rollback()
            return False
    
    async def get_subscriptions(
        self, 
        db: AsyncSession, 
        *, 
        subscriber_id: int
    ) -> List[Subscription]:
        """Get all subscriptions for a subscriber"""
        result = await db.execute(
            select(Subscription)
            .options(selectinload(Subscription.list))
            .where(Subscription.subscriber_id == subscriber_id)
        )
        return result.scalars().all()
    
    async def get_stats(self, db: AsyncSession) -> Dict[str, int]:
        """Get subscriber statistics"""
        # Total subscribers
        total_result = await db.execute(
            select(func.count(self.model.id))
        )
        total = total_result.scalar() or 0
        
        # Enabled subscribers
        enabled_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.status == "enabled")
        )
        enabled = enabled_result.scalar() or 0
        
        # Disabled subscribers
        disabled_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.status == "disabled")
        )
        disabled = disabled_result.scalar() or 0
        
        # Blocklisted subscribers
        blocklisted_result = await db.execute(
            select(func.count(self.model.id))
            .where(self.model.status == "blocklisted")
        )
        blocklisted = blocklisted_result.scalar() or 0
        
        return {
            'total': total,
            'enabled': enabled,
            'disabled': disabled,
            'blocklisted': blocklisted
        }
    
    async def search_subscribers(
        self,
        db: AsyncSession,
        *,
        query: str,
        limit: int = 10
    ) -> List[Subscriber]:
        """Search subscribers by email or name"""
        search_term = f"%{query}%"
        
        result = await db.execute(
            select(self.model)
            .where(
                or_(
                    self.model.email.ilike(search_term),
                    self.model.name.ilike(search_term),
                    self.model.first_name.ilike(search_term),
                    self.model.last_name.ilike(search_term)
                )
            )
            .limit(limit)
        )
        
        return result.scalars().all()
    
    async def update_status(
        self, 
        db: AsyncSession, 
        *, 
        subscriber_id: int, 
        status: str
    ) -> Optional[Subscriber]:
        """Update subscriber status"""
        db_obj = await self.get(db, id=subscriber_id)
        if db_obj:
            db_obj.status = status
            await db.commit()
            await db.refresh(db_obj)
        return db_obj
    
    async def get_by_list(
        self,
        db: AsyncSession,
        *,
        list_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Subscriber]:
        """Get subscribers for a specific list"""
        query = (
            select(self.model)
            .join(Subscription)
            .where(Subscription.list_id == list_id)
        )
        
        if status:
            query = query.where(Subscription.status == status)
        
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()


subscriber = CRUDSubscriber(Subscriber)