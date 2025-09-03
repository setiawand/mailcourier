import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.user import User
from app.services.user import user_service
from app.core.security import create_access_token


class TestAuthentication:
    """Test authentication functionality"""
    
    def test_login_success(self, client: TestClient, test_user: User):
        """Test successful login"""
        login_data = {
            "username": test_user.email,
            "password": "testpassword123"
        }
        response = client.post("/api/v1/auth/login", data=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_invalid_credentials(self, client: TestClient, test_user: User):
        """Test login with invalid credentials"""
        login_data = {
            "username": test_user.email,
            "password": "wrongpassword"
        }
        response = client.post("/api/v1/auth/login", data=login_data)
        
        assert response.status_code == 400
        assert "Incorrect email or password" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client: TestClient):
        """Test login with non-existent user"""
        login_data = {
            "username": "nonexistent@example.com",
            "password": "password123"
        }
        response = client.post("/api/v1/auth/login", data=login_data)
        
        assert response.status_code == 400
        assert "Incorrect email or password" in response.json()["detail"]
    
    def test_get_current_user(self, client: TestClient, user_token_headers: dict):
        """Test getting current user info"""
        response = client.get("/api/v1/auth/me", headers=user_token_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["is_active"] is True
    
    def test_get_current_user_unauthorized(self, client: TestClient):
        """Test getting current user without authentication"""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]
    
    def test_get_current_user_invalid_token(self, client: TestClient):
        """Test getting current user with invalid token"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401


class TestAuthenticationServices:
    """Test authentication service functions"""
    
    def test_authenticate_user_success(self, db_session: Session, test_user: User):
        """Test successful user authentication"""
        user = user_service.authenticate(db_session, email=test_user.email, password="testpassword123")
        
        assert user is not None
        assert user.email == test_user.email
    
    def test_authenticate_user_wrong_password(self, db_session: Session, test_user: User):
        """Test authentication with wrong password"""
        user = user_service.authenticate(db_session, email=test_user.email, password="wrongpassword")
        
        assert user is False
    
    def test_authenticate_user_nonexistent(self, db_session: Session):
        """Test authentication with non-existent user"""
        user = user_service.authenticate(db_session, email="nonexistent@example.com", password="password")
        
        assert user is False
    
    def test_create_access_token(self):
        """Test access token creation"""
        email = "test@example.com"
        token = create_access_token(subject=email)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_verify_password(self):
        """Test password verification"""
        password = "testpassword123"
        from app.core.security import get_password_hash
        
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
        assert verify_password("wrongpassword", hashed) is False


class TestUserRegistration:
    """Test user registration functionality"""
    
    def test_register_user_success(self, client: TestClient, superuser_token_headers: dict):
        """Test successful user registration"""
        user_data = {
            "email": "newuser@example.com",
            "password": "newpassword123",
            "full_name": "New User"
        }
        response = client.post(
            "/api/v1/users/", 
            json=user_data, 
            headers=superuser_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["full_name"] == user_data["full_name"]
        assert data["is_active"] is True
    
    def test_register_user_duplicate_email(self, client: TestClient, superuser_token_headers: dict, test_user: User):
        """Test registration with duplicate email"""
        user_data = {
            "email": test_user.email,
            "password": "password123",
            "full_name": "Duplicate User"
        }
        response = client.post(
            "/api/v1/users/", 
            json=user_data, 
            headers=superuser_token_headers
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]
    
    def test_register_user_unauthorized(self, client: TestClient):
        """Test registration without proper authorization"""
        user_data = {
            "email": "unauthorized@example.com",
            "password": "password123",
            "full_name": "Unauthorized User"
        }
        response = client.post("/api/v1/users/", json=user_data)
        
        assert response.status_code == 401