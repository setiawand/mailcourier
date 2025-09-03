from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db
from app.models.user import User
from app.models.campaign import Campaign, EmailLog
from app.models.subscriber import Subscriber
from app.core.celery import celery_app
from app.workers.email_tasks import (
    send_single_email,
    send_bulk_emails,
    send_test_email,
    send_template_email,
    cleanup_old_email_logs
)
from app.workers.campaign_tasks import (
    process_pending_campaigns,
    generate_campaign_analytics,
    cleanup_draft_campaigns,
    generate_list_growth_report
)

router = APIRouter()


@router.post("/send-test-email")
def send_test_email_endpoint(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    recipient_email: str,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None
) -> Dict[str, Any]:
    """Send a test email"""
    task = send_test_email.delay(
        recipient_email=recipient_email,
        subject=subject,
        html_content=html_content,
        text_content=text_content
    )
    
    return {
        "message": "Test email queued successfully",
        "task_id": task.id,
        "recipient": recipient_email
    }


@router.post("/send-template-email")
def send_template_email_endpoint(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    recipient_email: str,
    template_id: int,
    context: Optional[Dict[str, Any]] = None,
    campaign_id: Optional[int] = None,
    subscriber_id: Optional[int] = None
) -> Dict[str, Any]:
    """Send an email using a template with context data"""
    
    # Validate template exists
    from app.models.template import Template
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Validate campaign if provided
    if campaign_id:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Validate subscriber if provided
    if subscriber_id:
        subscriber = db.query(Subscriber).filter(Subscriber.id == subscriber_id).first()
        if not subscriber:
            raise HTTPException(status_code=404, detail="Subscriber not found")
    
    task = send_template_email.delay(
        recipient_email=recipient_email,
        template_id=template_id,
        context=context,
        campaign_id=campaign_id,
        subscriber_id=subscriber_id
    )
    
    return {
        "message": "Template email queued successfully",
        "task_id": task.id,
        "recipient": recipient_email,
        "template_id": template_id
    }


@router.post("/campaigns/{campaign_id}/send")
def send_campaign(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    campaign_id: int
) -> Dict[str, Any]:
    """Send a campaign to all subscribers"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if campaign.status not in ['draft', 'scheduled']:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot send campaign with status: {campaign.status}"
        )
    
    # Start the bulk email sending task
    task = send_bulk_emails.delay(campaign_id)
    
    return {
        "message": "Campaign sending started",
        "task_id": task.id,
        "campaign_id": campaign_id,
        "campaign_name": campaign.name
    }


@router.get("/tasks/{task_id}/status")
def get_task_status(
    *,
    current_user: User = Depends(get_current_active_user),
    task_id: str
) -> Dict[str, Any]:
    """Get the status of a Celery task"""
    task_result = celery_app.AsyncResult(task_id)
    
    result = {
        "task_id": task_id,
        "status": task_result.status,
        "result": task_result.result if task_result.ready() else None,
    }
    
    if task_result.status == 'PROGRESS':
        result["progress"] = task_result.info
    elif task_result.status == 'FAILURE':
        result["error"] = str(task_result.info)
    
    return result


@router.post("/tasks/{task_id}/cancel")
def cancel_task(
    *,
    current_user: User = Depends(get_current_active_user),
    task_id: str
) -> Dict[str, Any]:
    """Cancel a running Celery task"""
    celery_app.control.revoke(task_id, terminate=True)
    
    return {
        "message": "Task cancellation requested",
        "task_id": task_id
    }


@router.get("/campaigns/{campaign_id}/analytics")
def get_campaign_analytics(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    campaign_id: int
) -> Dict[str, Any]:
    """Get analytics for a campaign"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Generate analytics asynchronously
    task = generate_campaign_analytics.delay(campaign_id)
    
    return {
        "message": "Analytics generation started",
        "task_id": task.id,
        "campaign_id": campaign_id
    }


@router.get("/campaigns/{campaign_id}/email-logs")
def get_campaign_email_logs(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    campaign_id: int,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None
) -> Dict[str, Any]:
    """Get email logs for a campaign"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    query = db.query(EmailLog).filter(EmailLog.campaign_id == campaign_id)
    
    if status:
        query = query.filter(EmailLog.status == status)
    
    total = query.count()
    email_logs = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "email_logs": [
            {
                "id": log.id,
                "email": log.email,
                "status": log.status,
                "error_message": log.error_message,
                "sent_at": log.sent_at.isoformat() if log.sent_at else None,
                "opened_at": log.opened_at.isoformat() if log.opened_at else None,
                "clicked_at": log.clicked_at.isoformat() if log.clicked_at else None,
                "bounced_at": log.bounced_at.isoformat() if log.bounced_at else None,
            }
            for log in email_logs
        ]
    }


@router.post("/maintenance/cleanup-email-logs")
def cleanup_email_logs(
    *,
    current_user: User = Depends(get_current_active_user),
    days_old: int = 30
) -> Dict[str, Any]:
    """Clean up old email logs"""
    task = cleanup_old_email_logs.delay(days_old)
    
    return {
        "message": "Email logs cleanup started",
        "task_id": task.id,
        "days_old": days_old
    }


@router.post("/maintenance/cleanup-draft-campaigns")
def cleanup_draft_campaigns(
    *,
    current_user: User = Depends(get_current_active_user),
    days_old: int = 30
) -> Dict[str, Any]:
    """Clean up old draft campaigns"""
    task = cleanup_draft_campaigns.delay(days_old)
    
    return {
        "message": "Draft campaigns cleanup started",
        "task_id": task.id,
        "days_old": days_old
    }


@router.post("/maintenance/process-pending-campaigns")
def process_pending_campaigns_endpoint(
    *,
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    """Manually trigger processing of pending campaigns"""
    task = process_pending_campaigns.delay()
    
    return {
        "message": "Pending campaigns processing started",
        "task_id": task.id
    }


@router.get("/lists/{list_id}/growth-report")
def get_list_growth_report(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    list_id: int,
    days: int = 30
) -> Dict[str, Any]:
    """Generate growth report for a mailing list"""
    task = generate_list_growth_report.delay(list_id, days)
    
    return {
        "message": "Growth report generation started",
        "task_id": task.id,
        "list_id": list_id,
        "days": days
    }


@router.get("/worker-status")
def get_worker_status(
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    """Get Celery worker status"""
    try:
        # Get active workers
        inspect = celery_app.control.inspect()
        active_workers = inspect.active()
        registered_tasks = inspect.registered()
        stats = inspect.stats()
        
        return {
            "active_workers": active_workers or {},
            "registered_tasks": registered_tasks or {},
            "worker_stats": stats or {},
            "broker_url": celery_app.conf.broker_url,
            "result_backend": celery_app.conf.result_backend
        }
    except Exception as e:
        return {
            "error": f"Could not connect to Celery workers: {str(e)}",
            "active_workers": {},
            "registered_tasks": {},
            "worker_stats": {}
        }