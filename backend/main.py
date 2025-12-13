"""
Meadi-AI Backend - FastAPI Application
Main entry point for the patient management system
"""
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from database import init_db
from routers import patients_router
from routers.analysis_routes import router as analysis_router
from routers.reports import router as reports_router
from routers.imaging import router as imaging_router
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

# Environment configuration
API_V1_PREFIX = os.getenv("API_V1_PREFIX", "/api/v1")
PROJECT_NAME = os.getenv("PROJECT_NAME", "Meadi-AI")
VERSION = os.getenv("VERSION", "1.0.0")
BACKEND_CORS_ORIGINS = os.getenv("BACKEND_CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup: Initialize database
    print("🚀 Starting Meadi-AI Backend...")
    await init_db()
    print("✅ Database initialized successfully")
    
    # Test Celery connection for analysis system
    try:
        from celery_app import celery_app
        celery_app.control.inspect().ping()
        print("✅ Celery workers connected for multi-agent analysis")
    except Exception as e:
        print(f"⚠️ Celery workers not reachable: {str(e)}")
        print("   (Analysis features will be unavailable)")
    
    yield
    
    # Shutdown
    print("👋 Shutting down Meadi-AI Backend...")


# Create FastAPI application
app = FastAPI(
    title=PROJECT_NAME,
    description="AI-Powered Medical Analysis Platform - Patient Management API",
    version=VERSION,
    lifespan=lifespan,
    docs_url=f"{API_V1_PREFIX}/docs",
    redoc_url=f"{API_V1_PREFIX}/redoc",
    openapi_url=f"{API_V1_PREFIX}/openapi.json",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Mount static files for images
# Assuming 'img' folder is in the project root, one level up from backend
img_path = Path(__file__).parent.parent / "img"
img_path.mkdir(exist_ok=True) # Ensure it exists
app.mount("/img", StaticFiles(directory=str(img_path)), name="images")

# Mount DATA folder for DICOM files
data_path = Path(__file__).parent.parent / "DATA"
data_path.mkdir(exist_ok=True)
app.mount("/data", StaticFiles(directory=str(data_path)), name="data")

# Include routers
app.include_router(patients_router, prefix=API_V1_PREFIX)
app.include_router(analysis_router)  # Analysis routes have prefix built-in
app.include_router(reports_router)  # Reports routes have prefix built-in
app.include_router(imaging_router)


# Health check endpoint
@app.get("/", status_code=status.HTTP_200_OK)
async def root():
    """Root endpoint - health check"""
    return {
        "status": "healthy",
        "service": PROJECT_NAME,
        "version": VERSION,
        "message": "Meadi-AI Backend is running successfully! 🏥"
    }


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": PROJECT_NAME,
        "version": VERSION
    }


if __name__ == "__main__":
    import uvicorn
    
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=True,  # Enable auto-reload in development
        log_level="info"
    )
