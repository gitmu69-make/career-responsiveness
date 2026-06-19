"""
FastAPI application entry point For Career Intelligence API
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import logging.config

from app.config import settings
from app.database import init_db, SessionLocal
from app.api import auth
from app.api import jobs
from app.api import skills
from app.api import students
from app.api import analysis
from app.api import recommendations

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)

logger = logging.getLogger(__name__)


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    logger.info("Starting ADVMLabs Career Intelligence API...")
    init_db()
    logger.info("Database initialized")
    yield
    # Shutdown
    logger.info("Shutting down ADVMLabs Career Intelligence API...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered workforce alignment and career intelligence platform for West Africa",
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.advmlabs.com"]
)


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/api/docs",
        "endpoints": {
            "auth": "/api/auth",
            "jobs": "/api/jobs",
            "skills": "/api/skills",
            "students": "/api/students",
            "analysis": "/api/analysis",
            "recommendations": "/api/recommendations"   
        }
    }


# Include routers
app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(skills.router)
app.include_router(students.router)
app.include_router(analysis.router)
app.include_router(recommendations.router)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle unhandled exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info(f"API starting in {settings.ENVIRONMENT} mode")
    logger.info(f"Database: {settings.DATABASE_URL}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("API shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
