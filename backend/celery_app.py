"""
Celery Application Configuration
Multi-Agent Medical Analysis System
"""
from celery import Celery
import os
from dotenv import load_dotenv

load_dotenv('.env.analysis')

# Create Celery app
celery_app = Celery(
    'medical_analysis',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
    include=[
        'agents.history_agent',
        'agents.image_agent',
        'agents.drug_agent',
        'agents.research_agent',
        'agents.clinical_agent',
        'agents.orchestrator',
    ]
)

# Celery Configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json', 'pickle'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,  # 10 minutes hard limit
    task_soft_time_limit=540,  # 9 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    result_expires=3600,  # Results expire after 1 hour
    task_routes={
        'agents.history_agent.*': {'queue': 'history'},
        'agents.image_agent.*': {'queue': 'imaging'},
        'agents.drug_agent.*': {'queue': 'drug'},
        'agents.research_agent.*': {'queue': 'research'},
        'agents.clinical_agent.*': {'queue': 'clinical'},
        'agents.orchestrator.*': {'queue': 'orchestrator'},
    },
    task_default_priority=5,
    task_priority_steps=[1, 3, 5, 7, 9],  # Low to Critical
)

# Task result backend settings
celery_app.conf.result_backend_transport_options = {
    'retry_policy': {
        'timeout': 5.0
    }
}

if __name__ == '__main__':
    celery_app.start()
