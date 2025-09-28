"""
Simple configuration for the Internship Selection System
Replace the values below with your actual API keys and settings
"""

# OpenAI Configuration - REPLACE WITH YOUR ACTUAL API KEY
OPENAI_API_KEY = "your_openai_api_key_here"

# Database Configuration (SQLite for development)
DATABASE_URL = "sqlite:///./internship_selection.db"

# Email Configuration - REPLACE WITH YOUR EMAIL SETTINGS
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USERNAME = "your_email@gmail.com"
SMTP_PASSWORD = "your_app_password"

# Security
SECRET_KEY = "your_secret_key_here_change_this"

# Admin Configuration
ADMIN_EMAIL = "admin@company.com"

# Application Settings
DEBUG = True
HOST = "0.0.0.0"
PORT = 8000
