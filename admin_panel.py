from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from datetime import datetime, timedelta

from database import get_db, Candidate, Quiz, QuizResponse, VideoSubmission, AdminSettings
from csv_processor import CSVProcessor
from quiz_generator import QuizGenerator
from email_service import EmailService
from shortlisting_service import ShortlistingService
from scoring_system import ScoringSystem
from video_processor import VideoProcessor

app = FastAPI(title="Internship Selection Admin Panel")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize services
csv_processor = CSVProcessor()
quiz_generator = QuizGenerator()
email_service = EmailService()
shortlisting_service = ShortlistingService()
scoring_system = ScoringSystem()
video_processor = VideoProcessor()

@app.get("/", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Admin dashboard homepage"""
    return templates.TemplateResponse("admin_dashboard.html", {"request": request})

@app.post("/upload-candidates")
async def upload_candidates(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and process candidate CSV file"""
    try:
        # Save uploaded file temporarily
        file_path = f"temp_{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process CSV
        result = csv_processor.process_candidates_csv(file_path)
        
        # Clean up temp file
        import os
        os.remove(file_path)
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/create-quiz")
async def create_quiz(
    topic: str = Form(...),
    additional_info: str = Form(...),
    num_questions: int = Form(...),
    difficulty: str = Form("medium"),
    db: Session = Depends(get_db)
):
    """Create a new quiz"""
    try:
        result = quiz_generator.generate_quiz(topic, additional_info, num_questions, difficulty)
        
        if result["success"]:
            return JSONResponse(content={
                "success": True,
                "message": "Quiz created successfully",
                "quiz_id": result["quiz_id"],
                "time_limit": result["time_limit"]
            })
        else:
            raise HTTPException(status_code=500, detail=result["message"])
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/candidates")
async def get_candidates(
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get candidates with optional filtering"""
    try:
        if status == "quiz_completed":
            candidates = db.query(Candidate).filter(Candidate.quiz_completed == True).all()
        elif status == "shortlisted":
            candidates = db.query(Candidate).filter(Candidate.shortlisted == True).all()
        elif status == "video_submitted":
            candidates = db.query(Candidate).filter(Candidate.video_submitted == True).all()
        else:
            candidates = db.query(Candidate).all()
        
        return JSONResponse(content={
            "candidates": [
                {
                    "id": c.id,
                    "name": c.name,
                    "email": c.email,
                    "quiz_completed": c.quiz_completed,
                    "quiz_score": c.quiz_score,
                    "shortlisted": c.shortlisted,
                    "video_submitted": c.video_submitted,
                    "video_score": c.video_score,
                    "final_score": c.final_score
                }
                for c in candidates
            ]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/shortlist-candidates")
async def shortlist_candidates(
    percentage: float = Form(10.0),
    video_deadline: str = Form(...),
    db: Session = Depends(get_db)
):
    """Shortlist top percentage of candidates"""
    try:
        # Get all candidates who completed the quiz
        candidates = db.query(Candidate).filter(Candidate.quiz_completed == True).all()
        
        if not candidates:
            return JSONResponse(content={
                "success": False,
                "message": "No candidates have completed the quiz"
            })
        
        # Sort by quiz score
        candidates.sort(key=lambda x: x.quiz_score, reverse=True)
        
        # Calculate number to shortlist
        num_to_shortlist = max(1, int(len(candidates) * percentage / 100))
        shortlisted_candidates = candidates[:num_to_shortlist]
        
        # Update database
        for candidate in shortlisted_candidates:
            candidate.shortlisted = True
        
        # Update remaining candidates
        for candidate in candidates[num_to_shortlist:]:
            candidate.shortlisted = False
        
        db.commit()
        
        # Send emails
        deadline_dt = datetime.fromisoformat(video_deadline)
        
        # Shortlist emails
        shortlist_emails = [
            {"email": c.email, "name": c.name, "deadline": video_deadline}
            for c in shortlisted_candidates
        ]
        
        # Rejection emails
        rejection_emails = [
            {"email": c.email, "name": c.name}
            for c in candidates[num_to_shortlist:]
        ]
        
        # Send bulk emails
        shortlist_results = email_service.send_bulk_emails(shortlist_emails, "shortlist")
        rejection_results = email_service.send_bulk_emails(rejection_emails, "rejection")
        
        # Update admin settings
        admin_settings = db.query(AdminSettings).first()
        if not admin_settings:
            admin_settings = AdminSettings()
            db.add(admin_settings)
        
        admin_settings.video_deadline = deadline_dt
        admin_settings.shortlist_percentage = percentage
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "shortlisted_count": len(shortlisted_candidates),
            "rejected_count": len(candidates) - num_to_shortlist,
            "shortlist_emails_sent": shortlist_results["successful"],
            "rejection_emails_sent": rejection_results["successful"]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/set-grading-prompt")
async def set_grading_prompt(
    prompt: str = Form(...),
    db: Session = Depends(get_db)
):
    """Set the grading prompt for video submissions"""
    try:
        admin_settings = db.query(AdminSettings).first()
        if not admin_settings:
            admin_settings = AdminSettings()
            db.add(admin_settings)
        
        admin_settings.grading_prompt = prompt
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "message": "Grading prompt updated successfully"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/quiz/{quiz_id}")
async def get_quiz_details(quiz_id: int, db: Session = Depends(get_db)):
    """Get quiz details"""
    try:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        questions = json.loads(quiz.questions)
        
        return JSONResponse(content={
            "id": quiz.id,
            "topic": quiz.topic,
            "additional_info": quiz.additional_info,
            "number_of_questions": quiz.number_of_questions,
            "time_limit_minutes": quiz.time_limit_minutes,
            "questions": questions,
            "created_at": quiz.created_at.isoformat(),
            "is_active": quiz.is_active
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics")
async def get_analytics(db: Session = Depends(get_db)):
    """Get analytics data"""
    try:
        total_candidates = db.query(Candidate).count()
        quiz_completed = db.query(Candidate).filter(Candidate.quiz_completed == True).count()
        shortlisted = db.query(Candidate).filter(Candidate.shortlisted == True).count()
        video_submitted = db.query(Candidate).filter(Candidate.video_submitted == True).count()
        
        # Average scores
        from sqlalchemy import func
        avg_quiz_score = db.query(Candidate).filter(Candidate.quiz_completed == True).with_entities(
            func.avg(Candidate.quiz_score)
        ).scalar() or 0
        
        avg_video_score = db.query(Candidate).filter(Candidate.video_submitted == True).with_entities(
            func.avg(Candidate.video_score)
        ).scalar() or 0
        
        return JSONResponse(content={
            "total_candidates": total_candidates,
            "quiz_completed": quiz_completed,
            "shortlisted": shortlisted,
            "video_submitted": video_submitted,
            "completion_rate": (quiz_completed / total_candidates * 100) if total_candidates > 0 else 0,
            "shortlist_rate": (shortlisted / quiz_completed * 100) if quiz_completed > 0 else 0,
            "video_submission_rate": (video_submitted / shortlisted * 100) if shortlisted > 0 else 0,
            "average_quiz_score": round(avg_quiz_score, 2),
            "average_video_score": round(avg_video_score, 2)
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/deactivate-quiz/{quiz_id}")
async def deactivate_quiz(quiz_id: int, db: Session = Depends(get_db)):
    """Deactivate a quiz"""
    try:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        quiz.is_active = False
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "message": "Quiz deactivated successfully"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Get all quizzes
@app.get("/quizzes")
async def get_quizzes(db: Session = Depends(get_db)):
    try:
        quizzes = db.query(Quiz).order_by(Quiz.created_at.desc()).all()
        return JSONResponse(content={
            "success": True,
            "quizzes": [
                {
                    "id": quiz.id,
                    "topic": quiz.topic,
                    "num_questions": quiz.number_of_questions,
                    "difficulty": "medium",  # Default since we don't have difficulty field
                    "additional_info": quiz.additional_info,
                    "created_at": quiz.created_at.isoformat(),
                    "is_active": quiz.is_active
                }
                for quiz in quizzes
            ]
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Shortlisting endpoints
@app.post("/calculate-scores")
async def calculate_scores(db: Session = Depends(get_db)):
    """Calculate quiz scores for all candidates"""
    try:
        result = shortlisting_service.calculate_quiz_scores(db)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/shortlist-candidates")
async def shortlist_candidates(
    top_percentage: float = 10.0,
    db: Session = Depends(get_db)
):
    """Shortlist top percentage of candidates for video submission"""
    try:
        result = shortlisting_service.shortlist_top_candidates(db, top_percentage)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/shortlisting-results")
async def get_shortlisting_results(db: Session = Depends(get_db)):
    """Get shortlisting results and statistics"""
    try:
        result = shortlisting_service.get_shortlisting_results(db)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Delete operations
@app.delete("/quiz/{quiz_id}")
async def delete_quiz(quiz_id: int, db: Session = Depends(get_db)):
    """Delete a quiz"""
    try:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Delete related quiz responses first
        db.query(QuizResponse).filter(QuizResponse.quiz_id == quiz_id).delete()
        
        # Delete the quiz
        db.delete(quiz)
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "message": f"Quiz '{quiz.topic}' deleted successfully"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/candidate/{candidate_id}")
async def delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    """Delete a candidate"""
    try:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Delete related data first
        db.query(QuizResponse).filter(QuizResponse.candidate_id == candidate_id).delete()
        db.query(VideoSubmission).filter(VideoSubmission.candidate_id == candidate_id).delete()
        
        # Delete the candidate
        db.delete(candidate)
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "message": f"Candidate '{candidate.name}' deleted successfully"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/candidates/bulk")
async def bulk_delete_candidates(candidate_ids: List[int], db: Session = Depends(get_db)):
    """Bulk delete candidates"""
    try:
        deleted_count = 0
        errors = []
        
        for candidate_id in candidate_ids:
            try:
                candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
                if candidate:
                    # Delete related data first
                    db.query(QuizResponse).filter(QuizResponse.candidate_id == candidate_id).delete()
                    db.query(VideoSubmission).filter(VideoSubmission.candidate_id == candidate_id).delete()
                    
                    # Delete the candidate
                    db.delete(candidate)
                    deleted_count += 1
            except Exception as e:
                errors.append(f"Error deleting candidate {candidate_id}: {str(e)}")
        
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "deleted_count": deleted_count,
            "errors": errors,
            "message": f"Deleted {deleted_count} candidates"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/quizzes/bulk")
async def bulk_delete_quizzes(quiz_ids: List[int], db: Session = Depends(get_db)):
    """Bulk delete quizzes"""
    try:
        deleted_count = 0
        errors = []
        
        for quiz_id in quiz_ids:
            try:
                quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
                if quiz:
                    # Delete related quiz responses first
                    db.query(QuizResponse).filter(QuizResponse.quiz_id == quiz_id).delete()
                    
                    # Delete the quiz
                    db.delete(quiz)
                    deleted_count += 1
            except Exception as e:
                errors.append(f"Error deleting quiz {quiz_id}: {str(e)}")
        
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "deleted_count": deleted_count,
            "errors": errors,
            "message": f"Deleted {deleted_count} quizzes"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Get specific quiz details (removed duplicate endpoint)

# Quiz view page
@app.get("/quiz-view")
async def quiz_view_page(request: Request, id: int):
    try:
        return templates.TemplateResponse("quiz_view.html", {"request": request})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Send quiz emails to all candidates
@app.post("/send-quiz-emails")
async def send_quiz_emails_to_all(db: Session = Depends(get_db)):
    try:
        # Get the latest active quiz
        quiz = db.query(Quiz).filter(Quiz.is_active == True).order_by(Quiz.created_at.desc()).first()
        if not quiz:
            return JSONResponse(content={
                "success": False,
                "message": "No active quiz found. Please create a quiz first."
            })
        
        # Get all candidates
        candidates = db.query(Candidate).all()
        if not candidates:
            return JSONResponse(content={
                "success": False,
                "message": "No candidates found. Please upload candidates first."
            })
        
        email_service = EmailService()
        emails_sent = 0
        errors = []
        
        for candidate in candidates:
            try:
                # Generate quiz link
                quiz_link = f"http://localhost:8000/quiz/{candidate.id}"
                
                # Send email
                email_sent = email_service.send_quiz_invitation(
                    candidate.email,
                    candidate.name,
                    quiz_link
                )
                
                if email_sent:
                    emails_sent += 1
                else:
                    errors.append(f"Failed to send email to {candidate.email}")
                    
            except Exception as e:
                errors.append(f"Error sending email to {candidate.email}: {str(e)}")
        
        return JSONResponse(content={
            "success": True,
            "emails_sent": emails_sent,
            "total_candidates": len(candidates),
            "errors": errors
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Send specific quiz emails to all candidates
@app.post("/send-quiz-emails/{quiz_id}")
async def send_specific_quiz_emails(quiz_id: int, db: Session = Depends(get_db)):
    try:
        # Get the specific quiz
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            return JSONResponse(content={
                "success": False,
                "message": "Quiz not found."
            })
        
        # Get all candidates
        candidates = db.query(Candidate).all()
        if not candidates:
            return JSONResponse(content={
                "success": False,
                "message": "No candidates found. Please upload candidates first."
            })
        
        email_service = EmailService()
        emails_sent = 0
        errors = []
        
        for candidate in candidates:
            try:
                # Generate quiz link
                quiz_link = f"http://localhost:8000/quiz/{candidate.id}"
                
                # Send email
                email_sent = email_service.send_quiz_invitation(
                    candidate.email,
                    candidate.name,
                    quiz_link
                )
                
                if email_sent:
                    emails_sent += 1
                else:
                    errors.append(f"Failed to send email to {candidate.email}")
                    
            except Exception as e:
                errors.append(f"Error sending email to {candidate.email}: {str(e)}")
        
        return JSONResponse(content={
            "success": True,
            "emails_sent": emails_sent,
            "total_candidates": len(candidates),
            "errors": errors
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
