import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.subscriber import Subscriber
from app.models.mailing_list import MailingList


class TestSubscriberAPI:
    """Test subscriber API endpoints"""
    
    def test_get_subscribers(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber):
        """Test getting list of subscribers"""
        response = client.get("/api/v1/subscribers/", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(sub["email"] == test_subscriber.email for sub in data)
    
    def test_get_subscriber_by_id(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber):
        """Test getting subscriber by ID"""
        response = client.get(f"/api/v1/subscribers/{test_subscriber.id}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_subscriber.email
        assert data["name"] == test_subscriber.name
        assert data["status"] == test_subscriber.status
    
    def test_get_nonexistent_subscriber(self, client: TestClient, user_token_headers: dict):
        """Test getting non-existent subscriber"""
        response = client.get("/api/v1/subscribers/99999", headers=user_token_headers)
        
        assert response.status_code == 404
        assert "Subscriber not found" in response.json()["detail"]
    
    def test_create_subscriber(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test creating a new subscriber"""
        subscriber_data = {
            "email": "newsubscriber@example.com",
            "name": "New Subscriber",
            "status": "confirmed",
            "list_ids": [test_mailing_list.id]
        }
        response = client.post(
            "/api/v1/subscribers/", 
            json=subscriber_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == subscriber_data["email"]
        assert data["name"] == subscriber_data["name"]
        assert data["status"] == subscriber_data["status"]
    
    def test_create_subscriber_duplicate_email(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber):
        """Test creating subscriber with duplicate email"""
        subscriber_data = {
            "email": test_subscriber.email,
            "name": "Duplicate Subscriber",
            "status": "confirmed"
        }
        response = client.post(
            "/api/v1/subscribers/", 
            json=subscriber_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_create_subscriber_invalid_email(self, client: TestClient, user_token_headers: dict):
        """Test creating subscriber with invalid email"""
        subscriber_data = {
            "email": "invalid-email",
            "name": "Invalid Email Subscriber",
            "status": "confirmed"
        }
        response = client.post(
            "/api/v1/subscribers/", 
            json=subscriber_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_update_subscriber(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber):
        """Test updating subscriber information"""
        update_data = {
            "name": "Updated Subscriber Name",
            "status": "unsubscribed"
        }
        response = client.put(
            f"/api/v1/subscribers/{test_subscriber.id}", 
            json=update_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["status"] == update_data["status"]
        assert data["email"] == test_subscriber.email  # Email should remain unchanged
    
    def test_update_nonexistent_subscriber(self, client: TestClient, user_token_headers: dict):
        """Test updating non-existent subscriber"""
        update_data = {
            "name": "Non-existent Subscriber"
        }
        response = client.put(
            "/api/v1/subscribers/99999", 
            json=update_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 404
        assert "Subscriber not found" in response.json()["detail"]
    
    def test_delete_subscriber(self, client: TestClient, user_token_headers: dict, db_session: Session):
        """Test deleting a subscriber"""
        # Create a subscriber to delete
        subscriber = Subscriber(
            email="todelete@example.com",
            name="To Delete",
            status="confirmed"
        )
        db_session.add(subscriber)
        db_session.commit()
        db_session.refresh(subscriber)
        
        response = client.delete(f"/api/v1/subscribers/{subscriber.id}", headers=user_token_headers)
        
        assert response.status_code == 200
        assert "successfully deleted" in response.json()["message"]
        
        # Verify subscriber is deleted
        deleted_subscriber = db_session.query(Subscriber).filter(Subscriber.id == subscriber.id).first()
        assert deleted_subscriber is None
    
    def test_delete_nonexistent_subscriber(self, client: TestClient, user_token_headers: dict):
        """Test deleting non-existent subscriber"""
        response = client.delete("/api/v1/subscribers/99999", headers=user_token_headers)
        
        assert response.status_code == 404
        assert "Subscriber not found" in response.json()["detail"]
    
    def test_get_subscribers_unauthorized(self, client: TestClient):
        """Test getting subscribers without authentication"""
        response = client.get("/api/v1/subscribers/")
        
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]


class TestSubscriberFiltering:
    """Test subscriber filtering and search functionality"""
    
    def test_filter_subscribers_by_status(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test filtering subscribers by status"""
        # Create subscribers with different statuses
        confirmed_sub = Subscriber(
            email="confirmed@example.com",
            name="Confirmed Sub",
            status="confirmed",
            lists=[test_mailing_list]
        )
        pending_sub = Subscriber(
            email="pending@example.com",
            name="Pending Sub",
            status="pending",
            lists=[test_mailing_list]
        )
        db_session.add_all([confirmed_sub, pending_sub])
        db_session.commit()
        
        # Test filtering by confirmed status
        response = client.get("/api/v1/subscribers/?status=confirmed", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert all(sub["status"] == "confirmed" for sub in data)
        assert any(sub["email"] == "confirmed@example.com" for sub in data)
    
    def test_search_subscribers_by_email(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber):
        """Test searching subscribers by email"""
        search_term = test_subscriber.email.split("@")[0]  # Get username part
        response = client.get(f"/api/v1/subscribers/?search={search_term}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(search_term in sub["email"] for sub in data)
    
    def test_search_subscribers_by_name(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber):
        """Test searching subscribers by name"""
        search_term = "Test"  # Part of "Test Subscriber"
        response = client.get(f"/api/v1/subscribers/?search={search_term}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(search_term.lower() in sub["name"].lower() for sub in data)


class TestSubscriberListManagement:
    """Test subscriber list management functionality"""
    
    def test_add_subscriber_to_list(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test adding subscriber to mailing list"""
        # Create subscriber without lists
        subscriber = Subscriber(
            email="listtest@example.com",
            name="List Test",
            status="confirmed"
        )
        db_session.add(subscriber)
        db_session.commit()
        db_session.refresh(subscriber)
        
        response = client.post(
            f"/api/v1/subscribers/{subscriber.id}/lists/{test_mailing_list.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        assert "added to list" in response.json()["message"]
    
    def test_remove_subscriber_from_list(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber, test_mailing_list: MailingList):
        """Test removing subscriber from mailing list"""
        response = client.delete(
            f"/api/v1/subscribers/{test_subscriber.id}/lists/{test_mailing_list.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        assert "removed from list" in response.json()["message"]
    
    def test_get_subscriber_lists(self, client: TestClient, user_token_headers: dict, test_subscriber: Subscriber, test_mailing_list: MailingList):
        """Test getting lists for a subscriber"""
        response = client.get(f"/api/v1/subscribers/{test_subscriber.id}/lists", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(lst["id"] == test_mailing_list.id for lst in data)