import pytest
import asyncio
from typing import Generator, Dict, Any
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.database import Base, get_db
from main import app
from app.models.user import User
from app.models.subscriber import Subscriber
from app.models.mailing_list import MailingList
from app.models.campaign import Campaign
from app.models.template import Template
from app.core.security import get_password_hash
from app.core.security import create_access_token

# Test database URL (SQLite in-memory for fast tests)
TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def db_engine():
    """Create test database engine"""
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create test database session"""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session):
    """Create test client with database session override"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session) -> User:
    """Create a test user"""
    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpassword123"),
        full_name="Test User",
        is_active=True,
        is_superuser=False
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def superuser(db_session) -> User:
    """Create a test superuser"""
    user = User(
        email="admin@example.com",
        hashed_password=get_password_hash("adminpassword123"),
        full_name="Admin User",
        is_active=True,
        is_superuser=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def user_token_headers(test_user: User) -> Dict[str, str]:
    """Create authentication headers for test user"""
    access_token = create_access_token(subject=test_user.email)
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def superuser_token_headers(superuser: User) -> Dict[str, str]:
    """Create authentication headers for superuser"""
    access_token = create_access_token(subject=superuser.email)
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def test_mailing_list(db_session, test_user) -> MailingList:
    """Create a test mailing list"""
    mailing_list = MailingList(
        name="Test List",
        description="A test mailing list",
        type="public",
        optin="single",
        created_by=test_user.id
    )
    db_session.add(mailing_list)
    db_session.commit()
    db_session.refresh(mailing_list)
    return mailing_list


@pytest.fixture
def test_subscriber(db_session, test_mailing_list) -> Subscriber:
    """Create a test subscriber"""
    subscriber = Subscriber(
        email="subscriber@example.com",
        name="Test Subscriber",
        status="confirmed",
        lists=[test_mailing_list]
    )
    db_session.add(subscriber)
    db_session.commit()
    db_session.refresh(subscriber)
    return subscriber


@pytest.fixture
def test_template(db_session, test_user) -> Template:
    """Create a test email template"""
    template = Template(
        name="Test Template",
        type="campaign",
        subject="Test Subject: {{subscriber.name}}",
        body="<h1>Hello {{subscriber.name}}!</h1><p>Welcome to {{campaign.name}}.</p>",
        created_by=test_user.id
    )
    db_session.add(template)
    db_session.commit()
    db_session.refresh(template)
    return template


@pytest.fixture
def test_campaign(db_session, test_user, test_mailing_list, test_template) -> Campaign:
    """Create a test campaign"""
    campaign = Campaign(
        name="Test Campaign",
        subject="Test Campaign Subject",
        type="regular",
        status="draft",
        template_id=test_template.id,
        lists=[test_mailing_list],
        created_by=test_user.id
    )
    db_session.add(campaign)
    db_session.commit()
    db_session.refresh(campaign)
    return campaign


@pytest.fixture
def mock_celery_task():
    """Mock Celery task for testing"""
    class MockTask:
        def __init__(self, task_id="test-task-id"):
            self.id = task_id
            self.state = "PENDING"
            self.result = None
        
        def delay(self, *args, **kwargs):
            return self
        
        def apply_async(self, *args, **kwargs):
            return self
    
    return MockTask()


# Event loop fixture for async tests
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()