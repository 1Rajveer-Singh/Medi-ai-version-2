"""
System Metrics database model for monitoring
"""
from sqlalchemy import Column, String, Integer, DateTime, DECIMAL, Boolean
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from database import Base


class SystemMetric(Base):
    """
    System Metrics model for performance monitoring
    """
    __tablename__ = "system_metrics"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Metric Identifier
    metric_name = Column(String(100), nullable=False, index=True)
    metric_type = Column(String(50), nullable=False, index=True)  # counter, gauge, histogram, timer
    
    # Metric Value
    value = Column(DECIMAL(20, 4), nullable=False)
    unit = Column(String(50))  # seconds, bytes, percentage, count, etc.
    
    # Context
    service = Column(String(100), index=True)  # api, celery, database, cache
    component = Column(String(100))  # specific component or endpoint
    
    # API Metrics
    endpoint = Column(String(500))
    http_method = Column(String(10))
    status_code = Column(Integer)
    response_time_ms = Column(Integer)
    
    # Database Metrics
    query_count = Column(Integer)
    slow_query_count = Column(Integer)
    connection_pool_size = Column(Integer)
    active_connections = Column(Integer)
    
    # Cache Metrics
    cache_hits = Column(Integer)
    cache_misses = Column(Integer)
    cache_hit_rate = Column(DECIMAL(5, 2))  # Percentage
    
    # Celery/Queue Metrics
    queue_length = Column(Integer)
    active_tasks = Column(Integer)
    completed_tasks = Column(Integer)
    failed_tasks = Column(Integer)
    avg_task_duration_seconds = Column(DECIMAL(10, 2))
    
    # AI Agent Metrics
    agent_name = Column(String(100))
    agent_status = Column(String(50))
    predictions_count = Column(Integer)
    avg_confidence_score = Column(DECIMAL(5, 2))
    
    # System Resources
    cpu_usage_percent = Column(DECIMAL(5, 2))
    memory_usage_mb = Column(Integer)
    disk_usage_gb = Column(DECIMAL(10, 2))
    network_io_mb = Column(DECIMAL(10, 2))
    
    # Health Status
    is_healthy = Column(Boolean, default=True)
    error_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)
    
    # Additional Data
    tags = Column(JSONBCompat)  # Array of tags
    extra_data = Column(JSONBCompat)  # Additional metric data (renamed from 'metadata' to avoid SQLAlchemy conflict)
    
    # Timestamp
    timestamp = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    
    def __repr__(self):
        return f"<SystemMetric(id={self.id}, name='{self.metric_name}', value={self.value})>"
