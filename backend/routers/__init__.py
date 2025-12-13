"""
API routers
"""
# Import simple patient router
from .patients_enhanced import router as patients_router
from .analysis_routes import router as analysis_router
from .reports import router as reports_router

__all__ = ["patients_router", "analysis_router", "reports_router"]
