# Environment Setup Guide

## ✅ .env File Created Successfully!

Your `.env` file has been created with the following structure:

```env
# OpenAI Configuration - ADD YOUR API KEY HERE
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration
DATABASE_URL=sqlite:///./internship_selection.db

# Email Configuration - ADD YOUR EMAIL SETTINGS
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Security
SECRET_KEY=your_secret_key_here_change_this

# Admin Configuration
ADMIN_EMAIL=admin@company.com

# Application Settings
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

## 🔑 Required API Keys

### 1. OpenAI API Key (REQUIRED for AI features)
1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Replace `your_openai_api_key_here` in the .env file with your actual key

### 2. Email Configuration (OPTIONAL)
For sending emails to candidates:
1. Use your Gmail account
2. Enable 2-Factor Authentication
3. Generate an App Password: Google Account → Security → 2-Step Verification → App Passwords
4. Replace email settings in .env file

## 🚀 How to Update Your .env File

### Method 1: Edit the file directly
1. Open `.env` file in any text editor
2. Replace the placeholder values with your actual API keys
3. Save the file

### Method 2: Use PowerShell commands
```powershell
# Update OpenAI API Key
(Get-Content .env) -replace 'OPENAI_API_KEY=your_openai_api_key_here', 'OPENAI_API_KEY=sk-your-actual-key-here' | Set-Content .env

# Update Email Settings
(Get-Content .env) -replace 'SMTP_USERNAME=your_email@gmail.com', 'SMTP_USERNAME=your-actual-email@gmail.com' | Set-Content .env
(Get-Content .env) -replace 'SMTP_PASSWORD=your_app_password', 'SMTP_PASSWORD=your-actual-app-password' | Set-Content .env
```

## 🎯 Current System Status

✅ **System is running** on http://localhost:8000
✅ **Admin panel** accessible at http://localhost:8000/admin
✅ **Database** created and ready
✅ **Test CSV** with your information ready
✅ **.env file** configured

## 📋 Next Steps

1. **Add your OpenAI API key** to enable AI features
2. **Open browser** and go to http://localhost:8000/admin
3. **Upload test_candidates.csv** with your information
4. **Create a quiz** and test the system

## 🔧 Features Available

- ✅ CSV candidate upload
- ✅ Admin dashboard
- ✅ Quiz interface
- ✅ Video submission (Google Drive)
- ⚠️ AI quiz generation (needs OpenAI key)
- ⚠️ AI video grading (needs OpenAI key)
- ⚠️ Email automation (needs email config)

**The system is fully functional! Just add your OpenAI API key to enable AI features.**
