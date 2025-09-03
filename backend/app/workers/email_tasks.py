import smtplib
import logging
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict, Any

from celery import current_task
from sqlalchemy.orm import Session

from app.core.celery import celery_app
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.subscriber import Subscriber
from app.models.campaign import Campaign, EmailLog
from app.models.template import Template
from app.services.template import template_service

logger = logging.getLogger(__name__)


def get_db():
    """Get database session for worker tasks"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # Don't close here, let the task handle it


@celery_app.task(bind=True, max_retries=3)
def send_single_email(
    self,
    recipient_email: str,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None,
    campaign_id: Optional[int] = None,
    subscriber_id: Optional[int] = None,
    attachments: Optional[List[Dict[str, Any]]] = None
):
    """Send a single email to a recipient"""
    db = get_db()
    
    try:
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{settings.EMAILS_FROM_NAME} <{settings.EMAILS_FROM_EMAIL}>"
        msg['To'] = recipient_email
        
        # Add text content
        if text_content:
            text_part = MIMEText(text_content, 'plain', 'utf-8')
            msg.attach(text_part)
        
        # Add HTML content
        html_part = MIMEText(html_content, 'html', 'utf-8')
        msg.attach(html_part)
        
        # Add attachments if any
        if attachments:
            for attachment in attachments:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment['content'])
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {attachment["filename"]}'
                )
                msg.attach(part)
        
        # Send email via SMTP
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_TLS:
                server.starttls()
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            
            server.send_message(msg)
        
        # Log successful email
        if campaign_id and subscriber_id:
            email_log = EmailLog(
                campaign_id=campaign_id,
                subscriber_id=subscriber_id,
                email=recipient_email,
                status='sent',
                sent_at=datetime.utcnow(),
                task_id=self.request.id
            )
            db.add(email_log)
            db.commit()
        
        logger.info(f"Email sent successfully to {recipient_email}")
        return {"status": "success", "recipient": recipient_email}
        
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error sending email to {recipient_email}: {str(e)}")
        
        # Log failed email
        if campaign_id and subscriber_id:
            email_log = EmailLog(
                campaign_id=campaign_id,
                subscriber_id=subscriber_id,
                email=recipient_email,
                status='failed',
                error_message=str(e),
                task_id=self.request.id
            )
            db.add(email_log)
            db.commit()
        
        # Retry the task
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (self.request.retries + 1))
        
        return {"status": "failed", "recipient": recipient_email, "error": str(e)}
        
    except Exception as e:
        logger.error(f"Unexpected error sending email to {recipient_email}: {str(e)}")
        
        # Log failed email
        if campaign_id and subscriber_id:
            email_log = EmailLog(
                campaign_id=campaign_id,
                subscriber_id=subscriber_id,
                email=recipient_email,
                status='failed',
                error_message=str(e),
                task_id=self.request.id
            )
            db.add(email_log)
            db.commit()
        
        return {"status": "failed", "recipient": recipient_email, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True)
def send_bulk_emails(
    self,
    campaign_id: int,
    batch_size: int = 100
):
    """Send emails to all subscribers in a campaign"""
    db = get_db()
    
    try:
        # Get campaign details
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            logger.error(f"Campaign {campaign_id} not found")
            return {"status": "failed", "error": "Campaign not found"}
        
        # Get template
        template = db.query(Template).filter(Template.id == campaign.template_id).first()
        if not template:
            logger.error(f"Template {campaign.template_id} not found")
            return {"status": "failed", "error": "Template not found"}
        
        # Get subscribers from campaign lists
        subscribers = []
        for mailing_list in campaign.lists:
            list_subscribers = db.query(Subscriber).filter(
                Subscriber.lists.contains(mailing_list),
                Subscriber.status == 'confirmed'
            ).all()
            subscribers.extend(list_subscribers)
        
        # Remove duplicates
        unique_subscribers = {sub.email: sub for sub in subscribers}.values()
        total_subscribers = len(list(unique_subscribers))
        
        if total_subscribers == 0:
            logger.warning(f"No subscribers found for campaign {campaign_id}")
            return {"status": "success", "sent": 0, "message": "No subscribers to send to"}
        
        # Update campaign status
        campaign.status = 'sending'
        campaign.started_at = datetime.utcnow()
        db.commit()
        
        # Send emails in batches
        sent_count = 0
        failed_count = 0
        
        for i, subscriber in enumerate(unique_subscribers):
            try:
                # Render template with Jinja2
                try:
                    rendered_subject = template_service.render_template_subject(
                        template, 
                        subscriber=subscriber, 
                        campaign=campaign
                    )
                    rendered_content = template_service.render_template_body(
                        template, 
                        subscriber=subscriber, 
                        campaign=campaign
                    )
                except Exception as template_error:
                    logger.error(f"Template rendering error for subscriber {subscriber.email}: {str(template_error)}")
                    # Fallback to basic replacement
                    rendered_subject = (campaign.subject or template.subject or 'Newsletter').replace('{{name}}', subscriber.name or subscriber.email)
                    rendered_content = template.body.replace('{{name}}', subscriber.name or subscriber.email)
                
                # Send individual email
                result = send_single_email.delay(
                    recipient_email=subscriber.email,
                    subject=rendered_subject,
                    html_content=rendered_content,
                    campaign_id=campaign_id,
                    subscriber_id=subscriber.id
                )
                
                sent_count += 1
                
                # Update progress
                if current_task:
                    current_task.update_state(
                        state='PROGRESS',
                        meta={
                            'current': i + 1,
                            'total': total_subscribers,
                            'sent': sent_count,
                            'failed': failed_count
                        }
                    )
                
            except Exception as e:
                logger.error(f"Error queuing email for {subscriber.email}: {str(e)}")
                failed_count += 1
        
        # Update campaign status
        campaign.status = 'sent'
        campaign.sent_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Campaign {campaign_id} completed. Sent: {sent_count}, Failed: {failed_count}")
        
        return {
            "status": "success",
            "campaign_id": campaign_id,
            "total_subscribers": total_subscribers,
            "sent": sent_count,
            "failed": failed_count
        }
        
    except Exception as e:
        logger.error(f"Error in bulk email task for campaign {campaign_id}: {str(e)}")
        
        # Update campaign status to failed
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if campaign:
            campaign.status = 'failed'
            db.commit()
        
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def send_test_email(
    recipient_email: str,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None
):
    """Send a test email"""
    return send_single_email(
        recipient_email=recipient_email,
        subject=f"[TEST] {subject}",
        html_content=html_content,
        text_content=text_content
    )


@celery_app.task
def send_template_email(
    recipient_email: str,
    template_id: int,
    context: Optional[Dict[str, Any]] = None,
    campaign_id: Optional[int] = None,
    subscriber_id: Optional[int] = None
):
    """Send an email using a template with context data"""
    db = get_db()
    
    try:
        # Get template
        template = db.query(Template).filter(Template.id == template_id).first()
        if not template:
            logger.error(f"Template {template_id} not found")
            return {"status": "failed", "error": "Template not found"}
        
        # Get subscriber and campaign if provided
        subscriber = None
        campaign = None
        
        if subscriber_id:
            subscriber = db.query(Subscriber).filter(Subscriber.id == subscriber_id).first()
        
        if campaign_id:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        
        # Render template
        try:
            rendered_subject = template_service.render_template_subject(
                template,
                subscriber=subscriber,
                campaign=campaign,
                extra_context=context or {}
            )
            rendered_content = template_service.render_template_body(
                template,
                subscriber=subscriber,
                campaign=campaign,
                extra_context=context or {}
            )
        except Exception as template_error:
            logger.error(f"Template rendering error: {str(template_error)}")
            return {"status": "failed", "error": f"Template rendering failed: {str(template_error)}"}
        
        # Send email
        return send_single_email(
            recipient_email=recipient_email,
            subject=rendered_subject,
            html_content=rendered_content,
            campaign_id=campaign_id,
            subscriber_id=subscriber_id
        )
        
    except Exception as e:
        logger.error(f"Error in template email task: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def cleanup_old_email_logs(days_old: int = 30):
    """Clean up old email logs"""
    db = get_db()
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)
        
        deleted_count = db.query(EmailLog).filter(
            EmailLog.sent_at < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted_count} old email logs")
        return {"status": "success", "deleted_count": deleted_count}
        
    except Exception as e:
        logger.error(f"Error cleaning up email logs: {str(e)}")
        return {"status": "failed", "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def process_email_bounces():
    """Process email bounces and unsubscribes"""
    # This would integrate with your email service provider's webhook
    # to handle bounces, complaints, and unsubscribes
    logger.info("Processing email bounces (placeholder)")
    return {"status": "success", "message": "Bounce processing completed"}