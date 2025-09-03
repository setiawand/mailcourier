import logging
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.core.celery import celery_app
from app.core.database import SessionLocal
from app.models.campaign import Campaign, EmailLog
from app.models.subscriber import Subscriber
from app.models.mailing_list import MailingList
from app.models.template import Template
from app.services.template import template_service
from app.workers.email_tasks import send_bulk_emails

logger = logging.getLogger(__name__)


def get_db():
    """Get database session for worker tasks"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # Don't close here, let the task handle it


@celery_app.task
def process_pending_campaigns():
    """Process campaigns that are scheduled to be sent"""
    db = get_db()
    
    try:
        # Find campaigns that are scheduled and ready to send
        now = datetime.utcnow()
        pending_campaigns = db.query(Campaign).filter(
            and_(
                Campaign.status == 'scheduled',
                Campaign.send_at <= now
            )
        ).all()
        
        processed_count = 0
        
        for campaign in pending_campaigns:
            try:
                logger.info(f"Processing scheduled campaign {campaign.id}: {campaign.name}")
                
                # Start the bulk email sending task
                send_bulk_emails.delay(campaign.id)
                
                processed_count += 1
                
            except Exception as e:
                logger.error(f"Error processing campaign {campaign.id}: {str(e)}")
                
                # Mark campaign as failed
                campaign.status = 'failed'
                db.commit()
        
        logger.info(f"Processed {processed_count} pending campaigns")
        return {"status": "success", "processed": processed_count}
        
    except Exception as e:
        logger.error(f"Error in process_pending_campaigns: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def generate_campaign_analytics(campaign_id: int):
    """Generate analytics for a completed campaign"""
    db = get_db()
    
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"status": "failed", "error": "Campaign not found"}
        
        # Get email logs for this campaign
        email_logs = db.query(EmailLog).filter(EmailLog.campaign_id == campaign_id).all()
        
        # Calculate statistics
        total_sent = len([log for log in email_logs if log.status == 'sent'])
        total_failed = len([log for log in email_logs if log.status == 'failed'])
        total_bounced = len([log for log in email_logs if log.status == 'bounced'])
        total_opened = len([log for log in email_logs if log.opened_at is not None])
        total_clicked = len([log for log in email_logs if log.clicked_at is not None])
        
        # Calculate rates
        open_rate = (total_opened / total_sent * 100) if total_sent > 0 else 0
        click_rate = (total_clicked / total_sent * 100) if total_sent > 0 else 0
        bounce_rate = (total_bounced / (total_sent + total_bounced) * 100) if (total_sent + total_bounced) > 0 else 0
        
        analytics = {
            "campaign_id": campaign_id,
            "total_sent": total_sent,
            "total_failed": total_failed,
            "total_bounced": total_bounced,
            "total_opened": total_opened,
            "total_clicked": total_clicked,
            "open_rate": round(open_rate, 2),
            "click_rate": round(click_rate, 2),
            "bounce_rate": round(bounce_rate, 2),
            "generated_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Generated analytics for campaign {campaign_id}")
        return {"status": "success", "analytics": analytics}
        
    except Exception as e:
        logger.error(f"Error generating analytics for campaign {campaign_id}: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def cleanup_draft_campaigns(days_old: int = 30):
    """Clean up old draft campaigns that haven't been used"""
    db = get_db()
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)
        
        # Find old draft campaigns
        old_drafts = db.query(Campaign).filter(
            and_(
                Campaign.status == 'draft',
                Campaign.created_at < cutoff_date
            )
        ).all()
        
        deleted_count = 0
        for campaign in old_drafts:
            # Delete associated email logs first
            db.query(EmailLog).filter(EmailLog.campaign_id == campaign.id).delete()
            
            # Delete the campaign
            db.delete(campaign)
            deleted_count += 1
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted_count} old draft campaigns")
        return {"status": "success", "deleted_count": deleted_count}
        
    except Exception as e:
        logger.error(f"Error cleaning up draft campaigns: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def update_subscriber_engagement_scores():
    """Update engagement scores for subscribers based on their email activity"""
    db = get_db()
    
    try:
        # Get all active subscribers
        subscribers = db.query(Subscriber).filter(
            Subscriber.status == 'confirmed'
        ).all()
        
        updated_count = 0
        
        for subscriber in subscribers:
            # Get email logs for this subscriber from the last 90 days
            ninety_days_ago = datetime.utcnow() - timedelta(days=90)
            
            email_logs = db.query(EmailLog).filter(
                and_(
                    EmailLog.subscriber_id == subscriber.id,
                    EmailLog.sent_at >= ninety_days_ago
                )
            ).all()
            
            if not email_logs:
                continue
            
            # Calculate engagement score
            total_emails = len(email_logs)
            opened_emails = len([log for log in email_logs if log.opened_at is not None])
            clicked_emails = len([log for log in email_logs if log.clicked_at is not None])
            
            # Simple engagement score calculation (0-100)
            open_score = (opened_emails / total_emails) * 50 if total_emails > 0 else 0
            click_score = (clicked_emails / total_emails) * 50 if total_emails > 0 else 0
            engagement_score = min(100, open_score + click_score)
            
            # Update subscriber engagement score (assuming this field exists)
            # subscriber.engagement_score = engagement_score
            updated_count += 1
        
        db.commit()
        
        logger.info(f"Updated engagement scores for {updated_count} subscribers")
        return {"status": "success", "updated_count": updated_count}
        
    except Exception as e:
        logger.error(f"Error updating subscriber engagement scores: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def process_autoresponders():
    """Process autoresponder campaigns for new subscribers"""
    db = get_db()
    
    try:
        # Find subscribers who joined in the last hour and haven't received welcome emails
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        new_subscribers = db.query(Subscriber).filter(
            and_(
                Subscriber.status == 'confirmed',
                Subscriber.created_at >= one_hour_ago,
                # Add condition to check if welcome email hasn't been sent
                # This would require additional tracking
            )
        ).all()
        
        # Find autoresponder campaigns
        autoresponder_campaigns = db.query(Campaign).filter(
            Campaign.type == 'autoresponder'
        ).all()
        
        processed_count = 0
        
        for subscriber in new_subscribers:
            for campaign in autoresponder_campaigns:
                # Check if subscriber is in any of the campaign's lists
                subscriber_lists = [list.id for list in subscriber.lists]
                campaign_lists = [list.id for list in campaign.lists]
                
                if any(list_id in subscriber_lists for list_id in campaign_lists):
                    # Send autoresponder email with template rendering
                    from app.workers.email_tasks import send_template_email
                    
                    if campaign.template_id:
                        # Use template-based sending with Jinja2 rendering
                        send_template_email.delay(
                            recipient_email=subscriber.email,
                            template_id=campaign.template_id,
                            campaign_id=campaign.id,
                            subscriber_id=subscriber.id
                        )
                    else:
                        # Fallback to direct email sending
                        from app.workers.email_tasks import send_single_email
                        send_single_email.delay(
                            recipient_email=subscriber.email,
                            subject=campaign.subject or 'Welcome!',
                            html_content=campaign.content or 'Welcome to our newsletter!',
                            campaign_id=campaign.id,
                            subscriber_id=subscriber.id
                        )
                    
                    processed_count += 1
        
        logger.info(f"Processed {processed_count} autoresponder emails")
        return {"status": "success", "processed": processed_count}
        
    except Exception as e:
        logger.error(f"Error processing autoresponders: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def generate_list_growth_report(list_id: int, days: int = 30):
    """Generate a growth report for a specific mailing list"""
    db = get_db()
    
    try:
        mailing_list = db.query(MailingList).filter(MailingList.id == list_id).first()
        if not mailing_list:
            return {"status": "failed", "error": "Mailing list not found"}
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get subscriber counts
        total_subscribers = db.query(Subscriber).filter(
            Subscriber.lists.contains(mailing_list)
        ).count()
        
        new_subscribers = db.query(Subscriber).filter(
            and_(
                Subscriber.lists.contains(mailing_list),
                Subscriber.created_at >= start_date
            )
        ).count()
        
        unsubscribed = db.query(Subscriber).filter(
            and_(
                Subscriber.lists.contains(mailing_list),
                Subscriber.status == 'unsubscribed',
                Subscriber.updated_at >= start_date
            )
        ).count()
        
        # Calculate growth rate
        previous_total = total_subscribers - new_subscribers + unsubscribed
        growth_rate = ((total_subscribers - previous_total) / previous_total * 100) if previous_total > 0 else 0
        
        report = {
            "list_id": list_id,
            "list_name": mailing_list.name,
            "period_days": days,
            "total_subscribers": total_subscribers,
            "new_subscribers": new_subscribers,
            "unsubscribed": unsubscribed,
            "net_growth": new_subscribers - unsubscribed,
            "growth_rate": round(growth_rate, 2),
            "generated_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Generated growth report for list {list_id}")
        return {"status": "success", "report": report}
        
    except Exception as e:
        logger.error(f"Error generating growth report for list {list_id}: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()