from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import Config

Base = declarative_base()

class Candidate(Base):
    __tablename__ = "candidates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    quiz_completed = Column(Boolean, default=False)
    quiz_score = Column(Float, default=0.0)
    quiz_percentage = Column(Float, default=0.0)
    total_questions = Column(Integer, default=0)
    quiz_completed_at = Column(DateTime)
    shortlisted = Column(Boolean, default=False)
    shortlisted_at = Column(DateTime)
    video_submitted = Column(Boolean, default=False)
    video_score = Column(Float, default=0.0)
    video_submitted_at = Column(DateTime)
    final_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    quiz_responses = relationship("QuizResponse", back_populates="candidate")
    video_submission = relationship("VideoSubmission", back_populates="candidate", uselist=False)

class Quiz(Base):
    __tablename__ = "quizzes"
    
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, nullable=False)
    additional_info = Column(Text)
    number_of_questions = Column(Integer, nullable=False)
    time_limit_minutes = Column(Integer, nullable=False)
    questions = Column(Text)  # JSON string of questions
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    responses = relationship("QuizResponse", back_populates="quiz")

class QuizResponse(Base):
    __tablename__ = "quiz_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    quiz_id = Column(Integer, ForeignKey("quizzes.id"))
    responses = Column(Text)  # JSON string of responses
    score = Column(Float, default=0.0)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    candidate = relationship("Candidate", back_populates="quiz_responses")
    quiz = relationship("Quiz", back_populates="responses")

class VideoSubmission(Base):
    __tablename__ = "video_submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    video_url = Column(String)
    transcription = Column(Text)
    score = Column(Float, default=0.0)
    feedback = Column(Text)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    deadline = Column(DateTime)
    
    # Relationships
    candidate = relationship("Candidate", back_populates="video_submission")

class AdminSettings(Base):
    __tablename__ = "admin_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    video_deadline = Column(DateTime)
    grading_prompt = Column(Text)
    shortlist_percentage = Column(Float, default=10.0)
    updated_at = Column(DateTime, default=datetime.utcnow)

# Database setup
engine = create_engine(Config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
