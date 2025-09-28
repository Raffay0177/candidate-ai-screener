#!/usr/bin/env python3
"""
Startup script for the Internship Selection Automation System
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import fastapi
        import crewai
        import openai
        import pandas
        import sqlalchemy
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists"""
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("Please create a .env file with the following variables:")
        print("OPENAI_API_KEY=your_openai_api_key_here")
        print("DATABASE_URL=sqlite:///./internship_selection.db")
        print("SMTP_SERVER=smtp.gmail.com")
        print("SMTP_PORT=587")
        print("SMTP_USERNAME=your_email@gmail.com")
        print("SMTP_PASSWORD=your_app_password")
        print("SECRET_KEY=your_secret_key_here")
        print("ADMIN_EMAIL=admin@company.com")
        return False
    else:
        print("✅ .env file found")
        return True

def create_directories():
    """Create necessary directories"""
    directories = ['static/css', 'static/js', 'templates']
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    print("✅ Directories created")

def setup_database():
    """Setup database tables"""
    try:
        from database import create_tables
        create_tables()
        print("✅ Database tables created")
        return True
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        return False

def main():
    """Main startup function"""
    print("🚀 Starting Internship Selection Automation System")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        return
    
    # Check environment file
    if not check_env_file():
        return
    
    # Create directories
    create_directories()
    
    # Setup database
    if not setup_database():
        return
    
    print("\n✅ System setup complete!")
    print("\n📋 Available files:")
    print("- test_candidates.csv (with your information)")
    print("- sample_candidates.csv (sample data)")
    print("\n🌐 Access points:")
    print("- Admin Panel: http://localhost:8000/admin")
    print("- Quiz Interface: http://localhost:8000/quiz")
    print("- API Documentation: http://localhost:8000/docs")
    print("\n🚀 Starting the application...")
    
    # Start the application
    try:
        import uvicorn
        from main import app
        uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

if __name__ == "__main__":
    main()
