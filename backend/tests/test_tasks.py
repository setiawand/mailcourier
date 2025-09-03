import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta

from app.models.campaign import Campaign
from app.models.mailing_list import MailingList
from app.models.subscriber import Subscriber
from app.models.template import Template
from app.workers.email_tasks import send_single_email, send_bulk_emails, send_template_email
from app.workers.campaign_tasks import process_pending_campaigns, generate_campaign_analytics


class TestTasksAPI:
    """Test tasks API endpoints"""
    
    def test_send_test_email(self, client: TestClient, user_token_headers: dict, mock_celery_task):
        """Test sending test email via API"""
        email_data = {
            "to_email": "test@example.com",
            "subject": "Test Email",
            "content": "<h1>This is a test email</h1>"
        }
        response = client.post(
            "/api/v1/tasks/send-test-email",
            json=email_data,
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Test email task initiated" in data["message"]
    
    def test_send_template_email_api(self, client: TestClient, user_token_headers: dict, test_template: Template, test_campaign: Campaign, test_subscriber: Subscriber, mock_celery_task):
        """Test sending template email via API"""
        email_data = {
            "template_id": test_template.id,
            "campaign_id": test_campaign.id,
            "subscriber_id": test_subscriber.id,
            "context": {
                "name": "John Doe",
                "content": "Custom content"
            }
        }
        response = client.post(
            "/api/v1/tasks/send-template-email",
            json=email_data,
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Template email task initiated" in data["message"]
    
    def test_send_template_email_invalid_template(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign, test_subscriber: Subscriber):
        """Test sending template email with invalid template ID"""
        email_data = {
            "template_id": 99999,
            "campaign_id": test_campaign.id,
            "subscriber_id": test_subscriber.id,
            "context": {}
        }
        response = client.post(
            "/api/v1/tasks/send-template-email",
            json=email_data,
            headers=user_token_headers
        )
        
        assert response.status_code == 404
        assert "Template not found" in response.json()["detail"]
    
    def test_send_campaign(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign, mock_celery_task):
        """Test sending campaign via API"""
        response = client.post(
            f"/api/v1/tasks/send-campaign/{test_campaign.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Campaign sending task initiated" in data["message"]
    
    def test_send_nonexistent_campaign(self, client: TestClient, user_token_headers: dict):
        """Test sending non-existent campaign"""
        response = client.post(
            "/api/v1/tasks/send-campaign/99999",
            headers=user_token_headers
        )
        
        assert response.status_code == 404
        assert "Campaign not found" in response.json()["detail"]
    
    def test_get_task_status(self, client: TestClient, user_token_headers: dict, mock_celery_task):
        """Test getting task status"""
        # First create a task
        email_data = {
            "to_email": "test@example.com",
            "subject": "Test Email",
            "content": "<h1>Test</h1>"
        }
        response = client.post(
            "/api/v1/tasks/send-test-email",
            json=email_data,
            headers=user_token_headers
        )
        task_id = response.json()["task_id"]
        
        # Then check its status
        response = client.get(
            f"/api/v1/tasks/status/{task_id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "result" in data
    
    def test_process_campaigns(self, client: TestClient, user_token_headers: dict, mock_celery_task):
        """Test processing pending campaigns"""
        response = client.post(
            "/api/v1/tasks/process-campaigns",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Campaign processing task initiated" in data["message"]
    
    def test_generate_analytics(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign, mock_celery_task):
        """Test generating campaign analytics"""
        response = client.post(
            f"/api/v1/tasks/generate-analytics/{test_campaign.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Analytics generation task initiated" in data["message"]
    
    def test_cleanup_logs(self, client: TestClient, user_token_headers: dict, mock_celery_task):
        """Test cleaning up old email logs"""
        cleanup_data = {
            "days_old": 30
        }
        response = client.post(
            "/api/v1/tasks/cleanup-logs",
            json=cleanup_data,
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Log cleanup task initiated" in data["message"]
    
    def test_cleanup_draft_campaigns(self, client: TestClient, user_token_headers: dict, mock_celery_task):
        """Test cleaning up old draft campaigns"""
        response = client.post(
            "/api/v1/tasks/cleanup-drafts",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Draft cleanup task initiated" in data["message"]
    
    def test_generate_list_growth_report(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList, mock_celery_task):
        """Test generating list growth report"""
        response = client.post(
            f"/api/v1/tasks/list-growth-report/{test_mailing_list.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "List growth report task initiated" in data["message"]
    
    def test_tasks_unauthorized(self, client: TestClient):
        """Test accessing tasks without authentication"""
        response = client.post("/api/v1/tasks/process-campaigns")
        
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]


class TestEmailTasks:
    """Test email task functions"""
    
    @patch('app.workers.email_tasks.send_email')
    def test_send_single_email_task(self, mock_send_email, db_session: Session):
        """Test send single email task"""
        mock_send_email.return_value = True
        
        result = send_single_email(
            to_email="test@example.com",
            subject="Test Subject",
            content="<h1>Test Content</h1>",
            campaign_id=None,
            subscriber_id=None
        )
        
        assert result["success"] is True
        assert result["message"] == "Email sent successfully"
        mock_send_email.assert_called_once()
    
    @patch('app.workers.email_tasks.send_email')
    def test_send_single_email_task_failure(self, mock_send_email, db_session: Session):
        """Test send single email task failure"""
        mock_send_email.side_effect = Exception("SMTP Error")
        
        result = send_single_email(
            to_email="test@example.com",
            subject="Test Subject",
            content="<h1>Test Content</h1>",
            campaign_id=None,
            subscriber_id=None
        )
        
        assert result["success"] is False
        assert "SMTP Error" in result["error"]
    
    @patch('app.workers.email_tasks.send_single_email.delay')
    def test_send_bulk_emails_task(self, mock_send_single, db_session: Session, test_campaign: Campaign, test_subscriber: Subscriber):
        """Test send bulk emails task"""
        mock_send_single.return_value = MagicMock(id="task-123")
        
        result = send_bulk_emails(test_campaign.id)
        
        assert result["success"] is True
        assert result["campaign_id"] == test_campaign.id
        assert "emails_queued" in result
        mock_send_single.assert_called()
    
    @patch('app.services.template.template_service.render_template')
    @patch('app.workers.email_tasks.send_email')
    def test_send_template_email_task(self, mock_send_email, mock_render, db_session: Session, test_template: Template, test_campaign: Campaign, test_subscriber: Subscriber):
        """Test send template email task"""
        mock_render.return_value = "<html><body><h1>Hello John Doe!</h1></body></html>"
        mock_send_email.return_value = True
        
        context = {"name": "John Doe", "content": "Test content"}
        
        result = send_template_email(
            template_id=test_template.id,
            campaign_id=test_campaign.id,
            subscriber_id=test_subscriber.id,
            context=context
        )
        
        assert result["success"] is True
        assert result["template_id"] == test_template.id
        assert result["campaign_id"] == test_campaign.id
        assert result["subscriber_id"] == test_subscriber.id
        mock_render.assert_called_once_with(test_template.id, context)
        mock_send_email.assert_called_once()
    
    @patch('app.services.template.template_service.render_template')
    def test_send_template_email_task_render_failure(self, mock_render, db_session: Session, test_template: Template, test_campaign: Campaign, test_subscriber: Subscriber):
        """Test send template email task with render failure"""
        mock_render.side_effect = Exception("Template render error")
        
        context = {"name": "John Doe"}
        
        result = send_template_email(
            template_id=test_template.id,
            campaign_id=test_campaign.id,
            subscriber_id=test_subscriber.id,
            context=context
        )
        
        assert result["success"] is False
        assert "Template render error" in result["error"]


class TestCampaignTasks:
    """Test campaign task functions"""
    
    @patch('app.workers.email_tasks.send_bulk_emails.delay')
    def test_process_pending_campaigns_task(self, mock_send_bulk, db_session: Session, test_mailing_list: MailingList):
        """Test process pending campaigns task"""
        # Create a scheduled campaign
        scheduled_campaign = Campaign(
            name="Scheduled Campaign",
            subject="Scheduled Subject",
            content="<h1>Scheduled Content</h1>",
            status="scheduled",
            scheduled_at=datetime.utcnow() - timedelta(minutes=5),  # Past due
            lists=[test_mailing_list]
        )
        db_session.add(scheduled_campaign)
        db_session.commit()
        
        mock_send_bulk.return_value = MagicMock(id="bulk-task-123")
        
        result = process_pending_campaigns()
        
        assert result["success"] is True
        assert result["processed_count"] >= 1
        mock_send_bulk.assert_called()
        
        # Verify campaign status updated
        db_session.refresh(scheduled_campaign)
        assert scheduled_campaign.status == "sending"
    
    def test_generate_campaign_analytics_task(self, db_session: Session, test_campaign: Campaign):
        """Test generate campaign analytics task"""
        result = generate_campaign_analytics(test_campaign.id)
        
        assert result["success"] is True
        assert result["campaign_id"] == test_campaign.id
        assert "analytics" in result
        
        analytics = result["analytics"]
        assert "sent_count" in analytics
        assert "delivered_count" in analytics
        assert "opened_count" in analytics
        assert "clicked_count" in analytics
        assert "bounced_count" in analytics
        assert "open_rate" in analytics
        assert "click_rate" in analytics
        assert "bounce_rate" in analytics


class TestTaskErrorHandling:
    """Test task error handling and edge cases"""
    
    def test_send_email_invalid_campaign_id(self, db_session: Session):
        """Test sending email with invalid campaign ID"""
        result = send_single_email(
            to_email="test@example.com",
            subject="Test Subject",
            content="<h1>Test Content</h1>",
            campaign_id=99999,  # Non-existent campaign
            subscriber_id=None
        )
        
        # Should still succeed but log the invalid campaign ID
        assert result["success"] is True or "Campaign not found" in result.get("error", "")
    
    def test_send_template_email_invalid_template(self, db_session: Session, test_campaign: Campaign, test_subscriber: Subscriber):
        """Test sending template email with invalid template ID"""
        result = send_template_email(
            template_id=99999,  # Non-existent template
            campaign_id=test_campaign.id,
            subscriber_id=test_subscriber.id,
            context={}
        )
        
        assert result["success"] is False
        assert "Template not found" in result["error"]
    
    def test_send_template_email_invalid_campaign(self, db_session: Session, test_template: Template, test_subscriber: Subscriber):
        """Test sending template email with invalid campaign ID"""
        result = send_template_email(
            template_id=test_template.id,
            campaign_id=99999,  # Non-existent campaign
            subscriber_id=test_subscriber.id,
            context={}
        )
        
        assert result["success"] is False
        assert "Campaign not found" in result["error"]
    
    def test_send_template_email_invalid_subscriber(self, db_session: Session, test_template: Template, test_campaign: Campaign):
        """Test sending template email with invalid subscriber ID"""
        result = send_template_email(
            template_id=test_template.id,
            campaign_id=test_campaign.id,
            subscriber_id=99999,  # Non-existent subscriber
            context={}
        )
        
        assert result["success"] is False
        assert "Subscriber not found" in result["error"]
    
    def test_generate_analytics_invalid_campaign(self, db_session: Session):
        """Test generating analytics for invalid campaign ID"""
        result = generate_campaign_analytics(99999)  # Non-existent campaign
        
        assert result["success"] is False
        assert "Campaign not found" in result["error"]
    
    def test_send_bulk_emails_invalid_campaign(self, db_session: Session):
        """Test sending bulk emails for invalid campaign ID"""
        result = send_bulk_emails(99999)  # Non-existent campaign
        
        assert result["success"] is False
        assert "Campaign not found" in result["error"]


class TestTaskIntegration:
    """Test task integration scenarios"""
    
    @patch('app.workers.email_tasks.send_template_email.delay')
    def test_campaign_with_template_integration(self, mock_send_template, db_session: Session, test_template: Template, test_mailing_list: MailingList, test_subscriber: Subscriber):
        """Test campaign sending with template integration"""
        # Create campaign with template
        campaign = Campaign(
            name="Template Campaign",
            subject="Template Subject",
            content="<h1>Template Content</h1>",
            template_id=test_template.id,
            status="draft",
            lists=[test_mailing_list]
        )
        db_session.add(campaign)
        db_session.commit()
        db_session.refresh(campaign)
        
        mock_send_template.return_value = MagicMock(id="template-task-123")
        
        result = send_bulk_emails(campaign.id)
        
        assert result["success"] is True
        assert result["campaign_id"] == campaign.id
        mock_send_template.assert_called()
    
    @patch('app.workers.email_tasks.send_single_email.delay')
    def test_campaign_without_template_integration(self, mock_send_single, db_session: Session, test_mailing_list: MailingList, test_subscriber: Subscriber):
        """Test campaign sending without template integration"""
        # Create campaign without template
        campaign = Campaign(
            name="Plain Campaign",
            subject="Plain Subject",
            content="<h1>Plain Content</h1>",
            template_id=None,
            status="draft",
            lists=[test_mailing_list]
        )
        db_session.add(campaign)
        db_session.commit()
        db_session.refresh(campaign)
        
        mock_send_single.return_value = MagicMock(id="single-task-123")
        
        result = send_bulk_emails(campaign.id)
        
        assert result["success"] is True
        assert result["campaign_id"] == campaign.id
        mock_send_single.assert_called()