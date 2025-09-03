"""Background task workers for MailCourier.

This package contains Celery tasks for:
- Email sending and processing
- Campaign management and analytics
- Subscriber management and engagement tracking
- Automated cleanup and maintenance tasks
"""

from app.workers.email_tasks import (
    send_single_email,
    send_bulk_emails,
    send_test_email,
    cleanup_old_email_logs,
    process_email_bounces
)

from app.workers.campaign_tasks import (
    process_pending_campaigns,
    generate_campaign_analytics,
    cleanup_draft_campaigns,
    update_subscriber_engagement_scores,
    process_autoresponders,
    generate_list_growth_report
)

__all__ = [
    # Email tasks
    "send_single_email",
    "send_bulk_emails",
    "send_test_email",
    "cleanup_old_email_logs",
    "process_email_bounces",
    
    # Campaign tasks
    "process_pending_campaigns",
    "generate_campaign_analytics",
    "cleanup_draft_campaigns",
    "update_subscriber_engagement_scores",
    "process_autoresponders",
    "generate_list_growth_report",
]