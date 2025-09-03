import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.models.campaign import Campaign
from app.models.mailing_list import MailingList
from app.models.template import Template
from app.models.subscriber import Subscriber


class TestCampaignAPI:
    """Test campaign API endpoints"""
    
    def test_get_campaigns(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test getting list of campaigns"""
        response = client.get("/api/v1/campaigns/", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(camp["name"] == test_campaign.name for camp in data)
    
    def test_get_campaign_by_id(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test getting campaign by ID"""
        response = client.get(f"/api/v1/campaigns/{test_campaign.id}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == test_campaign.name
        assert data["subject"] == test_campaign.subject
        assert data["status"] == test_campaign.status
    
    def test_get_nonexistent_campaign(self, client: TestClient, user_token_headers: dict):
        """Test getting non-existent campaign"""
        response = client.get("/api/v1/campaigns/99999", headers=user_token_headers)
        
        assert response.status_code == 404
        assert "Campaign not found" in response.json()["detail"]
    
    def test_create_campaign(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList, test_template: Template):
        """Test creating a new campaign"""
        campaign_data = {
            "name": "New Test Campaign",
            "subject": "Test Campaign Subject",
            "content": "<h1>Test Campaign Content</h1>",
            "template_id": test_template.id,
            "list_ids": [test_mailing_list.id],
            "scheduled_at": (datetime.utcnow() + timedelta(hours=1)).isoformat()
        }
        response = client.post(
            "/api/v1/campaigns/", 
            json=campaign_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == campaign_data["name"]
        assert data["subject"] == campaign_data["subject"]
        assert data["status"] == "draft"
        assert data["template_id"] == test_template.id
    
    def test_create_campaign_without_template(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test creating campaign without template"""
        campaign_data = {
            "name": "No Template Campaign",
            "subject": "Campaign Without Template",
            "content": "<h1>Plain HTML Content</h1>",
            "list_ids": [test_mailing_list.id]
        }
        response = client.post(
            "/api/v1/campaigns/", 
            json=campaign_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == campaign_data["name"]
        assert data["template_id"] is None
    
    def test_create_campaign_invalid_schedule(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test creating campaign with past scheduled time"""
        campaign_data = {
            "name": "Invalid Schedule Campaign",
            "subject": "Past Schedule",
            "content": "<h1>Content</h1>",
            "list_ids": [test_mailing_list.id],
            "scheduled_at": (datetime.utcnow() - timedelta(hours=1)).isoformat()
        }
        response = client.post(
            "/api/v1/campaigns/", 
            json=campaign_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 400
        assert "future" in response.json()["detail"].lower()
    
    def test_update_campaign(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test updating campaign information"""
        update_data = {
            "name": "Updated Campaign Name",
            "subject": "Updated Subject",
            "content": "<h1>Updated Content</h1>"
        }
        response = client.put(
            f"/api/v1/campaigns/{test_campaign.id}", 
            json=update_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["subject"] == update_data["subject"]
        assert data["content"] == update_data["content"]
    
    def test_update_sent_campaign(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test updating campaign that has been sent (should fail)"""
        # Create a sent campaign
        sent_campaign = Campaign(
            name="Sent Campaign",
            subject="Sent Subject",
            content="<h1>Sent Content</h1>",
            status="sent",
            lists=[test_mailing_list]
        )
        db_session.add(sent_campaign)
        db_session.commit()
        db_session.refresh(sent_campaign)
        
        update_data = {
            "name": "Should Not Update"
        }
        response = client.put(
            f"/api/v1/campaigns/{sent_campaign.id}", 
            json=update_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 400
        assert "cannot be modified" in response.json()["detail"]
    
    def test_delete_campaign(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test deleting a campaign"""
        # Create a campaign to delete
        campaign = Campaign(
            name="To Delete Campaign",
            subject="Delete Subject",
            content="<h1>Delete Content</h1>",
            status="draft",
            lists=[test_mailing_list]
        )
        db_session.add(campaign)
        db_session.commit()
        db_session.refresh(campaign)
        
        response = client.delete(f"/api/v1/campaigns/{campaign.id}", headers=user_token_headers)
        
        assert response.status_code == 200
        assert "successfully deleted" in response.json()["message"]
        
        # Verify campaign is deleted
        deleted_campaign = db_session.query(Campaign).filter(Campaign.id == campaign.id).first()
        assert deleted_campaign is None
    
    def test_delete_sent_campaign(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test deleting sent campaign (should fail)"""
        # Create a sent campaign
        sent_campaign = Campaign(
            name="Sent Campaign",
            subject="Sent Subject",
            content="<h1>Sent Content</h1>",
            status="sent",
            lists=[test_mailing_list]
        )
        db_session.add(sent_campaign)
        db_session.commit()
        db_session.refresh(sent_campaign)
        
        response = client.delete(f"/api/v1/campaigns/{sent_campaign.id}", headers=user_token_headers)
        
        assert response.status_code == 400
        assert "cannot be deleted" in response.json()["detail"]


class TestCampaignExecution:
    """Test campaign execution functionality"""
    
    def test_send_campaign_now(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign, mock_celery_task):
        """Test sending campaign immediately"""
        response = client.post(f"/api/v1/campaigns/{test_campaign.id}/send", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Campaign sending initiated" in data["message"]
    
    def test_schedule_campaign(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test scheduling campaign for future delivery"""
        schedule_data = {
            "scheduled_at": (datetime.utcnow() + timedelta(hours=2)).isoformat()
        }
        response = client.post(
            f"/api/v1/campaigns/{test_campaign.id}/schedule",
            json=schedule_data,
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "scheduled"
        assert "scheduled_at" in data
    
    def test_cancel_scheduled_campaign(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test canceling scheduled campaign"""
        # Create a scheduled campaign
        scheduled_campaign = Campaign(
            name="Scheduled Campaign",
            subject="Scheduled Subject",
            content="<h1>Scheduled Content</h1>",
            status="scheduled",
            scheduled_at=datetime.utcnow() + timedelta(hours=1),
            lists=[test_mailing_list]
        )
        db_session.add(scheduled_campaign)
        db_session.commit()
        db_session.refresh(scheduled_campaign)
        
        response = client.post(f"/api/v1/campaigns/{scheduled_campaign.id}/cancel", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "draft"
        assert data["scheduled_at"] is None
    
    def test_send_test_email(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign, mock_celery_task):
        """Test sending test email for campaign"""
        test_data = {
            "email": "test@example.com"
        }
        response = client.post(
            f"/api/v1/campaigns/{test_campaign.id}/test",
            json=test_data,
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "Test email sent" in data["message"]
    
    def test_duplicate_campaign(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test duplicating an existing campaign"""
        response = client.post(f"/api/v1/campaigns/{test_campaign.id}/duplicate", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == f"Copy of {test_campaign.name}"
        assert data["subject"] == test_campaign.subject
        assert data["status"] == "draft"
        assert data["id"] != test_campaign.id


class TestCampaignAnalytics:
    """Test campaign analytics functionality"""
    
    def test_get_campaign_stats(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test getting campaign statistics"""
        response = client.get(f"/api/v1/campaigns/{test_campaign.id}/stats", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "sent_count" in data
        assert "delivered_count" in data
        assert "opened_count" in data
        assert "clicked_count" in data
        assert "bounced_count" in data
        assert "unsubscribed_count" in data
        assert "open_rate" in data
        assert "click_rate" in data
        assert "bounce_rate" in data
    
    def test_get_campaign_analytics(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test getting detailed campaign analytics"""
        response = client.get(f"/api/v1/campaigns/{test_campaign.id}/analytics", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "timeline" in data
        assert "geographic_data" in data
        assert "device_data" in data
        assert "link_clicks" in data
        assert isinstance(data["timeline"], list)
    
    def test_export_campaign_data(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test exporting campaign data"""
        response = client.get(f"/api/v1/campaigns/{test_campaign.id}/export", headers=user_token_headers)
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/csv; charset=utf-8"
        assert "attachment" in response.headers["content-disposition"]


class TestCampaignFiltering:
    """Test campaign filtering and search functionality"""
    
    def test_filter_campaigns_by_status(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test filtering campaigns by status"""
        # Create campaigns with different statuses
        draft_campaign = Campaign(
            name="Draft Campaign",
            subject="Draft Subject",
            content="<h1>Draft Content</h1>",
            status="draft",
            lists=[test_mailing_list]
        )
        sent_campaign = Campaign(
            name="Sent Campaign",
            subject="Sent Subject",
            content="<h1>Sent Content</h1>",
            status="sent",
            lists=[test_mailing_list]
        )
        db_session.add_all([draft_campaign, sent_campaign])
        db_session.commit()
        
        # Test filtering by draft status
        response = client.get("/api/v1/campaigns/?status=draft", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert all(camp["status"] == "draft" for camp in data)
        assert any(camp["name"] == "Draft Campaign" for camp in data)
    
    def test_search_campaigns_by_name(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test searching campaigns by name"""
        search_term = "Test"  # Part of "Test Campaign"
        response = client.get(f"/api/v1/campaigns/?search={search_term}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(search_term.lower() in camp["name"].lower() for camp in data)
    
    def test_search_campaigns_by_subject(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test searching campaigns by subject"""
        search_term = "Subject"  # Part of subject
        response = client.get(f"/api/v1/campaigns/?search={search_term}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(
            search_term.lower() in camp["subject"].lower() or 
            search_term.lower() in camp["name"].lower() 
            for camp in data
        )
    
    def test_filter_campaigns_by_date_range(self, client: TestClient, user_token_headers: dict, test_campaign: Campaign):
        """Test filtering campaigns by date range"""
        start_date = (datetime.utcnow() - timedelta(days=1)).isoformat()
        end_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
        
        response = client.get(
            f"/api/v1/campaigns/?start_date={start_date}&end_date={end_date}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1