"""
Video Submission Portal
Handles video submission for shortlisted candidates
"""

from fastapi import FastAPI, HTTPException, Depends, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from database import get_db, Candidate, VideoSubmission
from typing import Optional
from datetime import datetime, timedelta
import re

app = FastAPI(title="Video Submission Portal")
templates = Jinja2Templates(directory="templates")

@app.get("/video-submission", response_class=HTMLResponse)
async def video_submission_page(request: Request, email: str = None, db: Session = Depends(get_db)):
    """Video submission page for shortlisted candidates"""
    try:
        if not email:
            return templates.TemplateResponse("video_login.html", {
                "request": request
            })
        
        # Find candidate by email
        candidate = db.query(Candidate).filter(Candidate.email == email).first()
        if not candidate:
            return templates.TemplateResponse("video_login.html", {
                "request": request,
                "error": "Email not found. Please check your email address."
            })
        
        # Check if candidate is shortlisted
        if not candidate.shortlisted:
            return templates.TemplateResponse("video_not_eligible.html", {
                "request": request,
                "candidate": candidate
            })
        
        # Check if already submitted
        existing_submission = db.query(VideoSubmission).filter(
            VideoSubmission.candidate_id == candidate.id
        ).first()
        
        if existing_submission:
            return templates.TemplateResponse("video_submitted.html", {
                "request": request,
                "candidate": candidate,
                "submission": existing_submission
            })
        
        return templates.TemplateResponse("video_submission.html", {
            "request": request,
            "candidate": candidate
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/submit-video")
async def submit_video(
    candidate_email: str = Form(...),
    video_link: str = Form(...),
    db: Session = Depends(get_db)
):
    """Submit video response"""
    try:
        # Find candidate
        candidate = db.query(Candidate).filter(Candidate.email == candidate_email).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Check if shortlisted
        if not candidate.shortlisted:
            return JSONResponse(content={
                "success": False,
                "message": "You are not eligible for video submission"
            })
        
        # Validate video link
        if not is_valid_drive_link(video_link):
            return JSONResponse(content={
                "success": False,
                "message": "Please provide a valid public drive link (Google Drive, Dropbox, etc.)"
            })
        
        # Check if already submitted
        existing_submission = db.query(VideoSubmission).filter(
            VideoSubmission.candidate_id == candidate.id
        ).first()
        
        if existing_submission:
            return JSONResponse(content={
                "success": False,
                "message": "Video already submitted"
            })
        
        # Create video submission
        video_submission = VideoSubmission(
            candidate_id=candidate.id,
            video_link=video_link,
            submitted_at=datetime.utcnow(),
            status="submitted"
        )
        
        db.add(video_submission)
        
        # Update candidate record
        candidate.video_submitted = True
        candidate.video_submitted_at = datetime.utcnow()
        
        db.commit()
        
        return JSONResponse(content={
            "success": True,
            "message": "Video submitted successfully!",
            "submission_id": video_submission.id
        })
        
    except Exception as e:
        return JSONResponse(content={
            "success": False,
            "message": f"Error submitting video: {str(e)}"
        })

def is_valid_drive_link(link: str) -> bool:
    """Validate if the link is a valid public drive link"""
    # Check for common drive link patterns
    drive_patterns = [
        r'https://drive\.google\.com/',
        r'https://docs\.google\.com/',
        r'https://www\.dropbox\.com/',
        r'https://dropbox\.com/',
        r'https://onedrive\.live\.com/',
        r'https://1drv\.ms/',
        r'https://youtube\.com/',
        r'https://youtu\.be/',
        r'https://vimeo\.com/'
    ]
    
    for pattern in drive_patterns:
        if re.match(pattern, link, re.IGNORECASE):
            return True
    
    return False

@app.get("/video-status/{candidate_email}")
async def get_video_status(candidate_email: str, db: Session = Depends(get_db)):
    """Get video submission status for a candidate"""
    try:
        candidate = db.query(Candidate).filter(Candidate.email == candidate_email).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        video_submission = db.query(VideoSubmission).filter(
            VideoSubmission.candidate_id == candidate.id
        ).first()
        
        return {
            "candidate_name": candidate.name,
            "candidate_email": candidate.email,
            "shortlisted": candidate.shortlisted,
            "video_submitted": candidate.video_submitted,
            "video_submitted_at": candidate.video_submitted_at.isoformat() if candidate.video_submitted_at else None,
            "video_score": candidate.video_score,
            "submission": {
                "id": video_submission.id if video_submission else None,
                "video_link": video_submission.video_link if video_submission else None,
                "submitted_at": video_submission.submitted_at.isoformat() if video_submission else None,
                "status": video_submission.status if video_submission else None,
                "score": video_submission.score if video_submission else None,
                "feedback": video_submission.feedback if video_submission else None
            } if video_submission else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
