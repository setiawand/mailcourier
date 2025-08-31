from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
import logging
import os
from contextlib import asynccontextmanager

from app.api.v1.api import api_router
from app.core.config import settings
from app.db.database import engine
from app.models.base import Base

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting up MailCourier application...")
    
    # Create database tables
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down MailCourier application...")
    await engine.dispose()


# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="A modern newsletter and mailing list manager built with Python and Next.js",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An unexpected error occurred"
        }
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }


# Campaign tracking endpoint (for email opens)
@app.get("/campaign/{campaign_uuid}/track/{subscriber_uuid}")
async def track_email_open(
    campaign_uuid: str,
    subscriber_uuid: str,
    request: Request
):
    """Track email open events"""
    try:
        from app.services.campaign_service import CampaignService
        from app.services.email_service import EmailService
        from app.db.database import get_db
        
        # Get user agent and IP
        user_agent = request.headers.get("user-agent")
        ip_address = request.client.host
        
        # Track the open event
        email_service = EmailService()
        campaign_service = CampaignService(email_service)
        
        async for db in get_db():
            await campaign_service.track_email_open(
                db=db,
                campaign_uuid=campaign_uuid,
                subscriber_uuid=subscriber_uuid,
                user_agent=user_agent,
                ip_address=ip_address
            )
            break
        
        # Return 1x1 transparent pixel
        pixel_data = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x21\xF9\x04\x01\x00\x00\x00\x00\x2C\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x04\x01\x00\x3B'
        
        return Response(
            content=pixel_data,
            media_type="image/gif",
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to track email open: {e}")
        # Still return pixel even if tracking fails
        pixel_data = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\x21\xF9\x04\x01\x00\x00\x00\x00\x2C\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x04\x01\x00\x3B'
        return Response(content=pixel_data, media_type="image/gif")


# Unsubscribe endpoint
@app.get("/unsubscribe/{subscriber_uuid}")
async def unsubscribe_page(subscriber_uuid: str):
    """Unsubscribe page"""
    # In a real implementation, this would render an unsubscribe page
    # For now, return a simple JSON response
    return {
        "message": "Unsubscribe page",
        "subscriber_uuid": subscriber_uuid,
        "note": "This would typically render an HTML unsubscribe form"
    }


# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


# Serve static files (for uploaded assets, etc.)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )