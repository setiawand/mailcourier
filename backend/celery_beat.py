#!/usr/bin/env python3
"""Celery beat scheduler startup script for MailCourier.

This script starts the Celery beat scheduler to handle periodic tasks.

Usage:
    python celery_beat.py
    
Or with celery command:
    celery -A app.core.celery beat --loglevel=info
"""

import os
import sys
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.celery import celery_app

if __name__ == "__main__":
    # Set environment variables if not already set
    os.environ.setdefault("CELERY_APP", "app.core.celery")
    
    # Start the beat scheduler
    celery_app.worker_main([
        "beat",
        "--loglevel=info",
        "--schedule=/tmp/celerybeat-schedule",  # Schedule file location
        "--pidfile=/tmp/celerybeat.pid",  # PID file location
    ])