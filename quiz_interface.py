from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List, Dict
import json
from datetime import datetime, timedelta

from database import get_db, Candidate, Quiz, QuizResponse
from quiz_generator import QuizGenerator

app = FastAPI(title="Quiz Interface")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize services
quiz_generator = QuizGenerator()

@app.get("/take/{quiz_id}", response_class=HTMLResponse)
async def quiz_page(request: Request, quiz_id: int, email: str = None, db: Session = Depends(get_db)):
    """Quiz access with email authentication"""
    try:
        # Get quiz
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # If no email provided, show email input form
        if not email:
            return templates.TemplateResponse("quiz_login.html", {
                "request": request,
                "quiz_id": quiz_id,
                "quiz": quiz
            })
        
        # Find candidate by email
        candidate = db.query(Candidate).filter(Candidate.email == email).first()
        if not candidate:
            return templates.TemplateResponse("quiz_login.html", {
                "request": request,
                "quiz_id": quiz_id,
                "quiz": quiz,
                "error": "Email not found. Please check your email address."
            })
        
        # Check if candidate already completed quiz
        if candidate.quiz_completed:
            return templates.TemplateResponse("quiz_completed.html", {
                "request": request,
                "candidate": candidate,
                "quiz": quiz
            })
        
        # Parse questions
        questions = json.loads(quiz.questions)
        
        return templates.TemplateResponse("quiz.html", {
            "request": request,
            "candidate": candidate,
            "quiz": quiz,
            "questions": questions["questions"]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/quiz/{candidate_id}/{token}", response_class=HTMLResponse)
async def quiz_page_with_auth(request: Request, candidate_id: int, token: str, db: Session = Depends(get_db)):
    """Quiz page for candidates"""
    try:
        # Verify candidate exists
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Check if candidate already completed quiz
        if candidate.quiz_completed:
            return templates.TemplateResponse("quiz_completed.html", {
                "request": request,
                "candidate": candidate
            })
        
        # Get active quiz
        quiz = db.query(Quiz).filter(Quiz.is_active == True).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="No active quiz found")
        
        # Parse questions
        questions = json.loads(quiz.questions)
        
        return templates.TemplateResponse("quiz.html", {
            "request": request,
            "candidate": candidate,
            "quiz": quiz,
            "questions": questions["questions"]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/submit-quiz")
async def submit_quiz(
    candidate_email: str,
    quiz_id: int,
    responses: List[int],
    db: Session = Depends(get_db)
):
    """Submit quiz responses"""
    try:
        # Get candidate by email
        candidate = db.query(Candidate).filter(Candidate.email == candidate_email).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Check if already completed
        if candidate.quiz_completed:
            return JSONResponse(content={
                "success": False,
                "message": "Quiz already completed"
            })
        
        # Get quiz
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Grade the quiz
        grade_result = quiz_generator.grade_quiz_response(quiz.id, responses)
        
        if not grade_result["success"]:
            raise HTTPException(status_code=500, detail=grade_result["message"])
        
        # Update candidate record
        candidate.quiz_completed = True
        candidate.quiz_score = grade_result["score"]
        candidate.total_questions = grade_result["total_questions"]
        candidate.quiz_completed_at = datetime.utcnow()
        
        # Save quiz response
        quiz_response = QuizResponse(
            candidate_id=candidate.id,
            quiz_id=quiz.id,
            responses=json.dumps(responses),
            score=grade_result["score"],
            submitted_at=datetime.utcnow()
        )
        
        db.add(quiz_response)
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "score": grade_result["score"],
            "total_questions": grade_result["total_questions"],
            "percentage": grade_result["percentage"],
            "candidate_name": candidate.name,
            "candidate_email": candidate.email
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/quiz-completed/{candidate_id}", response_class=HTMLResponse)
async def quiz_completed_page(request: Request, candidate_id: int, db: Session = Depends(get_db)):
    """Quiz completed page"""
    try:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        return templates.TemplateResponse("quiz_completed.html", {
            "request": request,
            "candidate": candidate
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/video-submission", response_class=HTMLResponse)
async def video_submission_page(request: Request):
    """Video submission page"""
    return templates.TemplateResponse("video_submission.html", {"request": request})

@app.post("/submit-video")
async def submit_video(
    candidate_id: int,
    video_url: str,
    db: Session = Depends(get_db)
):
    """Submit video for evaluation"""
    try:
        # Get candidate
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Check if candidate is shortlisted
        if not candidate.shortlisted:
            return JSONResponse(content={
                "success": False,
                "message": "Candidate not shortlisted"
            })
        
        # Check if video already submitted
        if candidate.video_submitted:
            return JSONResponse(content={
                "success": False,
                "message": "Video already submitted"
            })
        
        # Update candidate record
        candidate.video_submitted = True
        candidate.video_submitted_at = datetime.utcnow()
        
        # Save video submission
        video_submission = VideoSubmission(
            candidate_id=candidate_id,
            video_url=video_url,
            submitted_at=datetime.utcnow()
        )
        
        db.add(video_submission)
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "message": "Video submitted successfully"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
