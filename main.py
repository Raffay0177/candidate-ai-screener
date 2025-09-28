"""
Internship Selection Automation System
Main application entry point
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn
from contextlib import asynccontextmanager

from database import create_tables, get_db
from admin_panel import app as admin_app
from quiz_interface import app as quiz_app
from video_submission import app as video_app
from config import Config

# Create main FastAPI app
app = FastAPI(
    title="Internship Selection Automation System",
    description="Automated internship selection process with quiz generation, video submission, and AI-powered evaluation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include sub-applications
app.mount("/admin", admin_app)
app.mount("/quiz", quiz_app)
app.mount("/video-submission", video_app)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    create_tables()
    print("Database tables created successfully")
    yield
    # Shutdown
    print("Application shutdown")

app.router.lifespan_context = lifespan

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Internship Selection Automation System",
        "version": "1.0.0",
        "endpoints": {
            "admin": "/admin",
            "quiz": "/quiz",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "internship-selection"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=Config.HOST,
        port=Config.PORT,
        reload=Config.DEBUG
    )
