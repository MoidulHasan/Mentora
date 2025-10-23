"""
Main FastAPI application for AI Tutoring Assistant
"""
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from src.api.routes import router
from src.core.database import init_db
from src.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting AI Tutoring Assistant...")
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")

    # Seed some sample topics
    from src.core.database import SessionLocal
    from src.services.tutor_service import TutorService

    db = SessionLocal()
    try:
        existing_topics = TutorService.get_all_topics(db)
        if not existing_topics:
            logger.info("Seeding sample topics...")
            sample_topics = [
                ("Python Basics", "Introduction to Python programming", "Programming"),
                ("Data Structures", "Arrays, Lists, Trees, Graphs", "Computer Science"),
                ("Calculus", "Derivatives and Integrals", "Mathematics"),
                ("Machine Learning", "Introduction to ML concepts", "AI"),
                ("Web Development", "HTML, CSS, JavaScript basics", "Programming"),
            ]
            for name, desc, cat in sample_topics:
                TutorService.create_topic(db, name, desc, cat)
            logger.info("Sample topics seeded successfully")
    finally:
        db.close()

    yield

    # Shutdown
    logger.info("Shutting down AI Tutoring Assistant...")


# Create FastAPI app
app = FastAPI(
    title="AI Tutoring Assistant",
    description="An intelligent tutoring system powered by LangChain and LangGraph",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": str(exc) if settings.DEBUG_MODE else "An unexpected error occurred"
        }
    )


# Include API routes
app.include_router(router, prefix="/api/v1", tags=["Tutoring"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to AI Tutoring Assistant",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG_MODE
    )
