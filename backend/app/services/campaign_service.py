import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from app.models.campaign import Campaign
from app.models.subscriber import Subscriber
from app.models.subscription import Subscription
from app.models.list import List as MailingList
from app.models.template import Template
from app.models.campaign_view import CampaignView
from app.services.email_service import EmailService
from app.core.config import settings

logger = logging.getLogger(__name__)


class CampaignService:
    """Service for managing and sending campaigns"""
    
    def __init__(self, email_service: EmailService):
        self.email_service = email_service
    
    async def send_campaign(
        self, 
        db: AsyncSession, 
        campaign_id: int,
        batch_size: int = 100,
        delay_between_batches: float = 1.0
    ) -> Dict[str, Any]:
        """Send campaign to all subscribers"""
        try:
            # Get campaign with related data
            result = await db.execute(
                select(Campaign)
                .options(
                    selectinload(Campaign.lists),
                    selectinload(Campaign.template)
                )
                .where(Campaign.id == campaign_id)
            )
            campaign = result.scalar_one_or_none()
            
            if not campaign:
                raise ValueError(f"Campaign {campaign_id} not found")
            
            if campaign.status != "running":
                raise ValueError(f"Campaign {campaign_id} is not in running status")
            
            # Get all subscribers from campaign lists
            subscribers = await self._get_campaign_subscribers(db, campaign)
            
            if not subscribers:
                logger.warning(f"No subscribers found for campaign {campaign_id}")
                return {
                    'status': 'completed',
                    'total_subscribers': 0,
                    'sent': 0,
                    'failed': 0,
                    'errors': []
                }
            
            logger.info(f"Starting campaign {campaign_id} for {len(subscribers)} subscribers")
            
            # Update campaign status
            campaign.started_at = func.now()
            campaign.to_send = len(subscribers)
            await db.commit()
            
            # Send emails in batches
            total_sent = 0
            total_failed = 0
            all_errors = []
            
            for i in range(0, len(subscribers), batch_size):
                batch = subscribers[i:i + batch_size]
                
                # Prepare email data for batch
                email_batch = []
                for subscriber in batch:
                    try:
                        email_data = await self._prepare_email_data(
                            db, campaign, subscriber
                        )
                        email_batch.append(email_data)
                    except Exception as e:
                        logger.error(f"Failed to prepare email for subscriber {subscriber.id}: {str(e)}")
                        total_failed += 1
                        all_errors.append({
                            'subscriber_id': subscriber.id,
                            'email': subscriber.email,
                            'error': f"Email preparation failed: {str(e)}"
                        })
                
                # Send batch
                if email_batch:
                    batch_result = self.email_service.send_bulk_emails(email_batch)
                    total_sent += batch_result['sent']
                    total_failed += batch_result['failed']
                    all_errors.extend(batch_result['failed_emails'])
                    
                    # Update campaign statistics
                    campaign.sent = total_sent
                    campaign.failed = total_failed
                    await db.commit()
                    
                    logger.info(
                        f"Campaign {campaign_id}: Batch {i//batch_size + 1} completed. "
                        f"Sent: {batch_result['sent']}, Failed: {batch_result['failed']}"
                    )
                
                # Delay between batches to avoid overwhelming SMTP server
                if delay_between_batches > 0 and i + batch_size < len(subscribers):
                    await asyncio.sleep(delay_between_batches)
            
            # Mark campaign as finished
            campaign.status = "finished"
            campaign.finished_at = func.now()
            await db.commit()
            
            logger.info(
                f"Campaign {campaign_id} completed. "
                f"Total sent: {total_sent}, Total failed: {total_failed}"
            )
            
            return {
                'status': 'completed',
                'total_subscribers': len(subscribers),
                'sent': total_sent,
                'failed': total_failed,
                'errors': all_errors
            }
            
        except Exception as e:
            logger.error(f"Campaign {campaign_id} failed: {str(e)}")
            
            # Mark campaign as failed
            try:
                campaign.status = "cancelled"
                campaign.finished_at = func.now()
                await db.commit()
            except:
                pass
            
            raise
    
    async def _get_campaign_subscribers(
        self, 
        db: AsyncSession, 
        campaign: Campaign
    ) -> List[Subscriber]:
        """Get all active subscribers for campaign lists"""
        if not campaign.lists:
            return []
        
        list_ids = [mailing_list.id for mailing_list in campaign.lists]
        
        # Get confirmed subscribers from all campaign lists
        result = await db.execute(
            select(Subscriber)
            .join(Subscription)
            .where(
                and_(
                    Subscription.list_id.in_(list_ids),
                    Subscription.status == "confirmed",
                    Subscriber.status == "enabled"
                )
            )
            .distinct()
        )
        
        return result.scalars().all()
    
    async def _prepare_email_data(
        self, 
        db: AsyncSession, 
        campaign: Campaign, 
        subscriber: Subscriber
    ) -> Dict[str, Any]:
        """Prepare email data for a specific subscriber"""
        # Render email content with subscriber data
        rendered_body = await self._render_email_content(
            campaign, subscriber
        )
        
        # Generate tracking pixel URL
        tracking_url = f"{settings.BASE_URL}/campaign/{campaign.uuid}/track/{subscriber.uuid}"
        
        # Add tracking pixel to HTML content
        if '<body' in rendered_body.lower():
            tracking_pixel = f'<img src="{tracking_url}" width="1" height="1" style="display:none;" />'
            rendered_body = rendered_body.replace('</body>', f'{tracking_pixel}</body>')
        
        # Generate unsubscribe URL
        unsubscribe_url = f"{settings.BASE_URL}/unsubscribe/{subscriber.uuid}"
        
        # Replace unsubscribe placeholder
        rendered_body = rendered_body.replace('{{ unsubscribe_url }}', unsubscribe_url)
        
        return {
            'to_email': subscriber.email,
            'subject': campaign.subject,
            'body': rendered_body,
            'from_email': campaign.from_email,
            'from_name': campaign.from_name,
            'reply_to': campaign.reply_to,
            'is_html': True,
            'headers': {
                'X-Campaign-ID': str(campaign.uuid),
                'X-Subscriber-ID': str(subscriber.uuid),
                'List-Unsubscribe': f'<{unsubscribe_url}>'
            },
            'subscriber_uuid': str(subscriber.uuid),
            'campaign_uuid': str(campaign.uuid)
        }
    
    async def _render_email_content(
        self, 
        campaign: Campaign, 
        subscriber: Subscriber
    ) -> str:
        """Render email content with subscriber variables"""
        content = campaign.body
        
        # Use template if available
        if campaign.template:
            # Simple template variable replacement
            # In a real implementation, you might use Jinja2 or similar
            template_vars = {
                'subscriber': {
                    'name': subscriber.name or subscriber.email,
                    'email': subscriber.email,
                    'first_name': subscriber.first_name or '',
                    'last_name': subscriber.last_name or '',
                    'uuid': str(subscriber.uuid)
                },
                'campaign': {
                    'name': campaign.name,
                    'uuid': str(campaign.uuid)
                }
            }
            
            try:
                content = campaign.template.render(template_vars)
            except Exception as e:
                logger.error(f"Template rendering failed: {str(e)}")
                content = campaign.body
        
        # Simple variable replacement for campaign body
        replacements = {
            '{{ subscriber.name }}': subscriber.name or subscriber.email,
            '{{ subscriber.email }}': subscriber.email,
            '{{ subscriber.first_name }}': subscriber.first_name or '',
            '{{ subscriber.last_name }}': subscriber.last_name or '',
            '{{ campaign.name }}': campaign.name,
        }
        
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, value)
        
        return content
    
    async def send_test_email(
        self, 
        db: AsyncSession, 
        campaign_id: int, 
        test_email: str
    ) -> bool:
        """Send test email for campaign"""
        try:
            # Get campaign
            result = await db.execute(
                select(Campaign)
                .options(selectinload(Campaign.template))
                .where(Campaign.id == campaign_id)
            )
            campaign = result.scalar_one_or_none()
            
            if not campaign:
                raise ValueError(f"Campaign {campaign_id} not found")
            
            # Create test subscriber
            test_subscriber = Subscriber(
                email=test_email,
                name="Test User",
                first_name="Test",
                last_name="User",
                uuid=uuid4()
            )
            
            # Prepare email data
            email_data = await self._prepare_email_data(
                db, campaign, test_subscriber
            )
            
            # Add test indicator to subject
            email_data['subject'] = f"[TEST] {email_data['subject']}"
            
            # Send email
            return self.email_service.send_email(**email_data)
            
        except Exception as e:
            logger.error(f"Failed to send test email: {str(e)}")
            return False
    
    async def track_email_open(
        self, 
        db: AsyncSession, 
        campaign_uuid: str, 
        subscriber_uuid: str,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None
    ) -> bool:
        """Track email open event"""
        try:
            # Get campaign and subscriber
            campaign_result = await db.execute(
                select(Campaign).where(Campaign.uuid == campaign_uuid)
            )
            campaign = campaign_result.scalar_one_or_none()
            
            subscriber_result = await db.execute(
                select(Subscriber).where(Subscriber.uuid == subscriber_uuid)
            )
            subscriber = subscriber_result.scalar_one_or_none()
            
            if not campaign or not subscriber:
                return False
            
            # Check if already tracked
            existing_view = await db.execute(
                select(CampaignView).where(
                    and_(
                        CampaignView.campaign_id == campaign.id,
                        CampaignView.subscriber_id == subscriber.id
                    )
                )
            )
            
            if existing_view.scalar_one_or_none():
                return True  # Already tracked
            
            # Create view record
            view = CampaignView(
                campaign_id=campaign.id,
                subscriber_id=subscriber.id,
                user_agent=user_agent,
                ip_address=ip_address
            )
            
            db.add(view)
            
            # Update campaign views count
            campaign.views = (campaign.views or 0) + 1
            
            await db.commit()
            
            logger.info(
                f"Tracked email open for campaign {campaign_uuid}, "
                f"subscriber {subscriber_uuid}"
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to track email open: {str(e)}")
            return False
    
    async def pause_campaign(
        self, 
        db: AsyncSession, 
        campaign_id: int
    ) -> bool:
        """Pause a running campaign"""
        try:
            result = await db.execute(
                select(Campaign).where(Campaign.id == campaign_id)
            )
            campaign = result.scalar_one_or_none()
            
            if not campaign:
                return False
            
            if campaign.status != "running":
                return False
            
            campaign.pause()
            await db.commit()
            
            logger.info(f"Campaign {campaign_id} paused")
            return True
            
        except Exception as e:
            logger.error(f"Failed to pause campaign {campaign_id}: {str(e)}")
            return False
    
    async def resume_campaign(
        self, 
        db: AsyncSession, 
        campaign_id: int
    ) -> bool:
        """Resume a paused campaign"""
        try:
            result = await db.execute(
                select(Campaign).where(Campaign.id == campaign_id)
            )
            campaign = result.scalar_one_or_none()
            
            if not campaign:
                return False
            
            if campaign.status != "paused":
                return False
            
            campaign.start()
            await db.commit()
            
            logger.info(f"Campaign {campaign_id} resumed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to resume campaign {campaign_id}: {str(e)}")
            return False
    
    async def get_campaign_stats(
        self, 
        db: AsyncSession, 
        campaign_id: int
    ) -> Dict[str, Any]:
        """Get detailed campaign statistics"""
        try:
            result = await db.execute(
                select(Campaign).where(Campaign.id == campaign_id)
            )
            campaign = result.scalar_one_or_none()
            
            if not campaign:
                return {}
            
            # Calculate rates
            open_rate = 0.0
            if campaign.sent and campaign.sent > 0:
                open_rate = (campaign.views or 0) / campaign.sent * 100
            
            return {
                'id': campaign.id,
                'name': campaign.name,
                'status': campaign.status,
                'to_send': campaign.to_send or 0,
                'sent': campaign.sent or 0,
                'failed': campaign.failed or 0,
                'views': campaign.views or 0,
                'open_rate': round(open_rate, 2),
                'started_at': campaign.started_at,
                'finished_at': campaign.finished_at,
                'created_at': campaign.created_at,
                'updated_at': campaign.updated_at
            }
            
        except Exception as e:
            logger.error(f"Failed to get campaign stats: {str(e)}")
            return {}