# Internship Selection Automation System

A comprehensive AI-powered internship selection system built with FastAPI, CrewAI, and OpenAI. This system automates the entire internship selection process from candidate management to final evaluation.

## Features

### 🎯 Core Functionality
- **CSV Candidate Import**: Upload candidate data via CSV files
- **Automated Email System**: Send quiz invitations and notifications
- **AI-Powered Quiz Generation**: Generate quizzes using OpenAI based on topics and requirements
- **Responsive Quiz Interface**: Modern, mobile-friendly quiz interface with timer
- **Video Submission System**: Secure video submission with transcription and AI grading
- **Portfolio Management**: Comprehensive candidate portfolio generation
- **Top 10% Shortlisting**: Automated shortlisting based on quiz performance
- **Modular CrewAI Agents**: Specialized AI agents for different tasks
- **Data Anonymization**: Privacy-focused data handling

### 🛠️ Technical Features
- **FastAPI Backend**: High-performance async API
- **SQLAlchemy ORM**: Robust database management
- **CrewAI Framework**: Modular AI agent system
- **OpenAI Integration**: GPT-4 for quiz generation and video grading
- **Responsive UI**: Bootstrap-based modern interface
- **Real-time Analytics**: Comprehensive dashboard with metrics
- **Email Automation**: SMTP-based email system
- **Data Export**: JSON/CSV export capabilities

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Admin Panel   │    │   Quiz Interface │    │ Video Submission│
│                 │    │                 │    │                 │
│ • Dashboard     │    │ • Quiz Taking   │    │ • Video Upload  │
│ • Analytics     │    │ • Timer         │    │ • Transcription │
│ • Management    │    │ • Results       │    │ • AI Grading    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Core System   │
                    │                 │
                    │ • Database      │
                    │ • Email Service │
                    │ • CrewAI Agents │
                    │ • Anonymization │
                    └─────────────────┘
```

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL (or SQLite for development)
- OpenAI API Key
- SMTP Email Configuration

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd internship-selection-system
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Environment Configuration**
Create a `.env` file:
```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://username:password@localhost:5432/internship_selection
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SECRET_KEY=your_secret_key_here
ADMIN_EMAIL=admin@company.com
```

4. **Database Setup**
```bash
python -c "from database import create_tables; create_tables()"
```

5. **Run the Application**
```bash
python main.py
```

## Usage

### Admin Panel
Access the admin panel at `http://localhost:8000/admin`

**Features:**
- Upload candidate CSV files
- Create and manage quizzes
- Monitor candidate progress
- Shortlist candidates
- Set video submission deadlines
- View analytics and reports

### Quiz Interface
Candidates access quizzes via email links: `http://localhost:8000/quiz/{candidate_id}/{token}`

**Features:**
- Responsive quiz interface
- Timer functionality
- Auto-submission
- Results display

### Video Submission
Shortlisted candidates submit videos at: `http://localhost:8000/quiz/video-submission`

**Features:**
- Video URL submission
- AI-powered transcription
- Automated grading
- Feedback generation

## API Endpoints

### Admin Endpoints
- `POST /admin/upload-candidates` - Upload candidate CSV
- `POST /admin/create-quiz` - Create new quiz
- `GET /admin/candidates` - Get candidates
- `POST /admin/shortlist-candidates` - Shortlist candidates
- `GET /admin/analytics` - Get analytics data

### Quiz Endpoints
- `GET /quiz/{candidate_id}/{token}` - Quiz page
- `POST /quiz/submit-quiz/{candidate_id}` - Submit quiz
- `GET /quiz/video-submission` - Video submission page
- `POST /quiz/submit-video` - Submit video

## Database Schema

### Core Tables
- **candidates**: Candidate information and progress
- **quizzes**: Quiz configurations and questions
- **quiz_responses**: Individual quiz responses
- **video_submissions**: Video submission data
- **admin_settings**: System configuration

### Key Fields
```sql
candidates:
- id, name, email
- quiz_completed, quiz_score
- shortlisted, video_submitted, video_score
- final_score, created_at

quizzes:
- id, topic, additional_info
- number_of_questions, time_limit_minutes
- questions (JSON), is_active

quiz_responses:
- candidate_id, quiz_id
- responses (JSON), score
- submitted_at
```

## CrewAI Agents

### Specialized Agents
1. **Quiz Generation Agent**: Creates educational quizzes
2. **Video Grading Agent**: Evaluates video submissions
3. **Candidate Analysis Agent**: Analyzes performance data
4. **Selection Coordinator**: Manages the entire process

### Agent Workflows
- Quiz generation based on topics and requirements
- Video transcription and grading
- Candidate performance analysis
- Selection process coordination

## Data Privacy & Anonymization

### Privacy Features
- **Data Anonymization**: All external processing uses anonymized data
- **Secure Storage**: Encrypted sensitive information
- **Access Control**: Role-based access to different features
- **Audit Trail**: Complete activity logging

### Anonymization Process
1. Generate anonymous IDs for candidates
2. Remove personally identifiable information
3. Maintain data relationships for analysis
4. Provide de-anonymization capabilities for admin

## Configuration

### Environment Variables
```env
# OpenAI Configuration
OPENAI_API_KEY=your_api_key

# Database Configuration
DATABASE_URL=postgresql://user:pass@localhost/db

# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email
SMTP_PASSWORD=your_password

# Security
SECRET_KEY=your_secret_key
```

### Admin Settings
- Video submission deadlines
- Grading prompts for video evaluation
- Shortlisting percentages
- Email templates and settings

## Deployment

### Production Deployment
1. **Database**: Use PostgreSQL for production
2. **Email**: Configure SMTP with proper credentials
3. **Security**: Set strong SECRET_KEY
4. **SSL**: Enable HTTPS for production
5. **Monitoring**: Set up logging and monitoring

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

## Monitoring & Analytics

### Built-in Analytics
- Candidate completion rates
- Quiz performance metrics
- Video submission statistics
- Overall selection metrics

### Key Metrics
- Total candidates
- Quiz completion rate
- Shortlisting rate
- Video submission rate
- Average scores (quiz, video, final)

## Troubleshooting

### Common Issues
1. **Database Connection**: Check DATABASE_URL configuration
2. **Email Sending**: Verify SMTP credentials
3. **OpenAI API**: Ensure valid API key and sufficient credits
4. **File Uploads**: Check file permissions and size limits

### Logs
- Application logs: Check console output
- Database logs: Check database server logs
- Email logs: Check SMTP server logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the troubleshooting section

## Roadmap

### Future Features
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Integration with HR systems
- [ ] Mobile app for candidates
- [ ] Advanced AI evaluation criteria
- [ ] Real-time notifications
- [ ] Bulk operations
- [ ] Custom email templates
- [ ] Advanced reporting
- [ ] API rate limiting
- [ ] User authentication
- [ ] Role-based permissions

---

**Built with ❤️ using FastAPI, CrewAI, and OpenAI**
