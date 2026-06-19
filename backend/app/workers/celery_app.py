"""
Celery configuration for background task processing
"""

import logging
from celery import Celery
from app.config import settings

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "career_intelligence",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        'app.workers.scraping_tasks',
        'app.workers.data_processing_tasks',
    ]
)

# Celery configuration
celery_app.conf.update(
    # Serialization
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Task execution
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes hard limit
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
    
    # Retry policy
    task_autoretry_for=(Exception,),
    task_max_retries=3,
    task_default_retry_delay=60,  # Retry after 1 minute
    
    # Result backend
    result_expires=3600,  # Results expire after 1 hour
    result_backend_transport_options={'master_name': 'mymaster'},
    
    # Worker configuration
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    
    # Scheduled tasks (Celery Beat)
    beat_schedule={
        'scrape-jobs-hourly': {
            'task': 'app.workers.scraping_tasks.scrape_all_jobs',
            'schedule': 3600.0,  # Every hour
            'options': {'queue': 'scraping'}
        },
        'update-skill-trends-daily': {
            'task': 'app.workers.data_processing_tasks.update_skill_trends',
            'schedule': 86400.0,  # Every 24 hours
            'options': {'queue': 'processing'}
        },
    }
)

logger.info("Celery app configured")
logger.info(f"Broker: {settings.REDIS_URL}")

if __name__ == '__main__':
    celery_app.start()
