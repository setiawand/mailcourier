#!/usr/bin/env python3
"""Celery worker startup script for MailCourier.

This script starts the Celery worker process to handle background tasks.

Usage:
    python celery_worker.py
    
Or with specific options:
    celery -A app.core.celery worker --loglevel=info --queues=email,campaign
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
    
    # Start the worker
    celery_app.worker_main([
        "worker",
        "--loglevel=info",
        "--queues=email,campaign,celery",  # Default queues
        "--concurrency=4",  # Number of worker processes
        "--max-tasks-per-child=1000",  # Restart workers after 1000 tasks
        "--time-limit=1800",  # 30 minutes hard time limit
        "--soft-time-limit=1500",  # 25 minutes soft time limit
    ])