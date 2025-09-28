# Setup Guide for Internship Selection System

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create Environment File
Create a `.env` file in the root directory with the following content:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration (SQLite for development)
DATABASE_URL=sqlite:///./internship_selection.db

# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Security
SECRET_KEY=your_secret_key_here

# Admin Configuration
ADMIN_EMAIL=admin@company.com

# Application Settings
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

### 3. Run the System
```bash
python run_system.py
```

Or manually:
```bash
python main.py
```

## Test Data

### CSV Files Available:
- `test_candidates.csv` - Contains your information (Muhammad Raffay Asim)
- `sample_candidates.csv` - Sample candidate data

### Upload Process:
1. Go to http://localhost:8000/admin
2. Click "Upload Candidates"
3. Select `test_candidates.csv` or `sample_candidates.csv`
4. Upload the file

## Access Points

- **Admin Panel**: http://localhost:8000/admin
- **Quiz Interface**: http://localhost:8000/quiz
- **API Documentation**: http://localhost:8000/docs
- **Video Submission**: http://localhost:8000/quiz/video-submission

## Video Submission Process

### For Candidates:
1. Upload video to Google Drive
2. Make it public (Anyone with link can view)
3. Copy the shareable link
4. Go to video submission page
5. Enter email and paste Google Drive link
6. Submit

### Google Drive Upload Steps:
1. Record your video
2. Go to https://drive.google.com
3. Click "New" → "File upload"
4. Select your video file
5. Right-click uploaded video → "Share"
6. Change to "Anyone with the link can view"
7. Copy the link

## System Features

### Admin Panel Features:
- Upload candidate CSV files
- Create AI-generated quizzes
- Monitor candidate progress
- Shortlist top 10% candidates
- Set video submission deadlines
- View analytics and reports

### Quiz Features:
- Responsive quiz interface
- Timer functionality
- Auto-submission
- Results display

### Video Submission Features:
- Google Drive integration
- AI-powered transcription
- Automated grading
- Feedback generation

## Troubleshooting

### Common Issues:
1. **Missing .env file**: Create it with the template above
2. **Database errors**: Delete `internship_selection.db` and restart
3. **Email not sending**: Check SMTP credentials
4. **OpenAI errors**: Verify API key and credits

### Reset System:
```bash
# Delete database file
rm internship_selection.db

# Restart application
python run_system.py
```

## Your Test Data

The system includes your information in `test_candidates.csv`:
- Name: Muhammad Raffay Asim
- Email: raffay.0177@gmail.com

You can use this to test the entire workflow from quiz invitation to video submission.
