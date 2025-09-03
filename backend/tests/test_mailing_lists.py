import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.mailing_list import MailingList
from app.models.subscriber import Subscriber


class TestMailingListAPI:
    """Test mailing list API endpoints"""
    
    def test_get_mailing_lists(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test getting list of mailing lists"""
        response = client.get("/api/v1/lists/", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(lst["name"] == test_mailing_list.name for lst in data)
    
    def test_get_mailing_list_by_id(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test getting mailing list by ID"""
        response = client.get(f"/api/v1/lists/{test_mailing_list.id}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == test_mailing_list.name
        assert data["description"] == test_mailing_list.description
        assert data["type"] == test_mailing_list.type
    
    def test_get_nonexistent_mailing_list(self, client: TestClient, user_token_headers: dict):
        """Test getting non-existent mailing list"""
        response = client.get("/api/v1/lists/99999", headers=user_token_headers)
        
        assert response.status_code == 404
        assert "Mailing list not found" in response.json()["detail"]
    
    def test_create_mailing_list(self, client: TestClient, user_token_headers: dict):
        """Test creating a new mailing list"""
        list_data = {
            "name": "New Test List",
            "description": "A new test mailing list",
            "type": "public"
        }
        response = client.post(
            "/api/v1/lists/", 
            json=list_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == list_data["name"]
        assert data["description"] == list_data["description"]
        assert data["type"] == list_data["type"]
        assert data["subscriber_count"] == 0
    
    def test_create_mailing_list_duplicate_name(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test creating mailing list with duplicate name"""
        list_data = {
            "name": test_mailing_list.name,
            "description": "Duplicate list",
            "type": "public"
        }
        response = client.post(
            "/api/v1/lists/", 
            json=list_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_create_mailing_list_invalid_type(self, client: TestClient, user_token_headers: dict):
        """Test creating mailing list with invalid type"""
        list_data = {
            "name": "Invalid Type List",
            "description": "List with invalid type",
            "type": "invalid_type"
        }
        response = client.post(
            "/api/v1/lists/", 
            json=list_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_update_mailing_list(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test updating mailing list information"""
        update_data = {
            "name": "Updated Test List",
            "description": "Updated description",
            "type": "private"
        }
        response = client.put(
            f"/api/v1/lists/{test_mailing_list.id}", 
            json=update_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["description"] == update_data["description"]
        assert data["type"] == update_data["type"]
    
    def test_update_nonexistent_mailing_list(self, client: TestClient, user_token_headers: dict):
        """Test updating non-existent mailing list"""
        update_data = {
            "name": "Non-existent List"
        }
        response = client.put(
            "/api/v1/lists/99999", 
            json=update_data, 
            headers=user_token_headers
        )
        
        assert response.status_code == 404
        assert "Mailing list not found" in response.json()["detail"]
    
    def test_delete_mailing_list(self, client: TestClient, user_token_headers: dict, db_session: Session):
        """Test deleting a mailing list"""
        # Create a mailing list to delete
        mailing_list = MailingList(
            name="To Delete List",
            description="List to be deleted",
            type="public"
        )
        db_session.add(mailing_list)
        db_session.commit()
        db_session.refresh(mailing_list)
        
        response = client.delete(f"/api/v1/lists/{mailing_list.id}", headers=user_token_headers)
        
        assert response.status_code == 200
        assert "successfully deleted" in response.json()["message"]
        
        # Verify mailing list is deleted
        deleted_list = db_session.query(MailingList).filter(MailingList.id == mailing_list.id).first()
        assert deleted_list is None
    
    def test_delete_nonexistent_mailing_list(self, client: TestClient, user_token_headers: dict):
        """Test deleting non-existent mailing list"""
        response = client.delete("/api/v1/lists/99999", headers=user_token_headers)
        
        assert response.status_code == 404
        assert "Mailing list not found" in response.json()["detail"]
    
    def test_get_mailing_lists_unauthorized(self, client: TestClient):
        """Test getting mailing lists without authentication"""
        response = client.get("/api/v1/lists/")
        
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]


class TestMailingListSubscribers:
    """Test mailing list subscriber management"""
    
    def test_get_list_subscribers(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList, test_subscriber: Subscriber):
        """Test getting subscribers for a mailing list"""
        response = client.get(f"/api/v1/lists/{test_mailing_list.id}/subscribers", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(sub["email"] == test_subscriber.email for sub in data)
    
    def test_add_subscriber_to_list(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test adding subscriber to mailing list"""
        # Create a subscriber not in the list
        subscriber = Subscriber(
            email="newlistsub@example.com",
            name="New List Subscriber",
            status="confirmed"
        )
        db_session.add(subscriber)
        db_session.commit()
        db_session.refresh(subscriber)
        
        response = client.post(
            f"/api/v1/lists/{test_mailing_list.id}/subscribers/{subscriber.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        assert "added to list" in response.json()["message"]
    
    def test_remove_subscriber_from_list(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList, test_subscriber: Subscriber):
        """Test removing subscriber from mailing list"""
        response = client.delete(
            f"/api/v1/lists/{test_mailing_list.id}/subscribers/{test_subscriber.id}",
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        assert "removed from list" in response.json()["message"]
    
    def test_bulk_add_subscribers(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test bulk adding subscribers to mailing list"""
        # Create multiple subscribers
        subscribers = [
            Subscriber(email=f"bulk{i}@example.com", name=f"Bulk {i}", status="confirmed")
            for i in range(3)
        ]
        db_session.add_all(subscribers)
        db_session.commit()
        
        subscriber_ids = [sub.id for sub in subscribers]
        response = client.post(
            f"/api/v1/lists/{test_mailing_list.id}/subscribers/bulk",
            json={"subscriber_ids": subscriber_ids},
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["added_count"] == 3
    
    def test_bulk_remove_subscribers(self, client: TestClient, user_token_headers: dict, db_session: Session, test_mailing_list: MailingList):
        """Test bulk removing subscribers from mailing list"""
        # Create and add subscribers to list
        subscribers = [
            Subscriber(email=f"bulkremove{i}@example.com", name=f"Bulk Remove {i}", status="confirmed", lists=[test_mailing_list])
            for i in range(2)
        ]
        db_session.add_all(subscribers)
        db_session.commit()
        
        subscriber_ids = [sub.id for sub in subscribers]
        response = client.delete(
            f"/api/v1/lists/{test_mailing_list.id}/subscribers/bulk",
            json={"subscriber_ids": subscriber_ids},
            headers=user_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["removed_count"] == 2


class TestMailingListFiltering:
    """Test mailing list filtering and search functionality"""
    
    def test_filter_lists_by_type(self, client: TestClient, user_token_headers: dict, db_session: Session):
        """Test filtering mailing lists by type"""
        # Create lists with different types
        public_list = MailingList(
            name="Public List",
            description="A public list",
            type="public"
        )
        private_list = MailingList(
            name="Private List",
            description="A private list",
            type="private"
        )
        db_session.add_all([public_list, private_list])
        db_session.commit()
        
        # Test filtering by public type
        response = client.get("/api/v1/lists/?type=public", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert all(lst["type"] == "public" for lst in data)
        assert any(lst["name"] == "Public List" for lst in data)
    
    def test_search_lists_by_name(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test searching mailing lists by name"""
        search_term = "Test"  # Part of "Test List"
        response = client.get(f"/api/v1/lists/?search={search_term}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(search_term.lower() in lst["name"].lower() for lst in data)
    
    def test_search_lists_by_description(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test searching mailing lists by description"""
        search_term = "test"  # Part of description
        response = client.get(f"/api/v1/lists/?search={search_term}", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(
            search_term.lower() in (lst["description"] or "").lower() or 
            search_term.lower() in lst["name"].lower() 
            for lst in data
        )


class TestMailingListStats:
    """Test mailing list statistics functionality"""
    
    def test_get_list_stats(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList, test_subscriber: Subscriber):
        """Test getting statistics for a mailing list"""
        response = client.get(f"/api/v1/lists/{test_mailing_list.id}/stats", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "subscriber_count" in data
        assert "confirmed_count" in data
        assert "pending_count" in data
        assert "unsubscribed_count" in data
        assert data["subscriber_count"] >= 1
    
    def test_get_list_growth_stats(self, client: TestClient, user_token_headers: dict, test_mailing_list: MailingList):
        """Test getting growth statistics for a mailing list"""
        response = client.get(f"/api/v1/lists/{test_mailing_list.id}/growth", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "daily_growth" in data
        assert "weekly_growth" in data
        assert "monthly_growth" in data
        assert isinstance(data["daily_growth"], list)
        assert isinstance(data["weekly_growth"], list)
        assert isinstance(data["monthly_growth"], list)