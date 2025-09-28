"""
Shortlisting Service
Handles quiz scoring, shortlisting top 10%, and video submission invitations
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from database import Candidate, Quiz, QuizResponse
from email_service import EmailService
from config import Config
from typing import List, Dict
import json

class ShortlistingService:
    def __init__(self):
        self.email_service = EmailService()
    
    def calculate_quiz_scores(self, db: Session) -> Dict:
        """Calculate and update quiz scores for all candidates"""
        try:
            # Get all candidates who completed the quiz
            candidates = db.query(Candidate).filter(Candidate.quiz_completed == True).all()
            
            if not candidates:
                return {
                    "success": False,
                    "message": "No candidates have completed the quiz yet"
                }
            
            # Calculate scores and percentages
            for candidate in candidates:
                if candidate.quiz_score is not None and candidate.total_questions is not None:
                    percentage = (candidate.quiz_score / candidate.total_questions) * 100
                    candidate.quiz_percentage = round(percentage, 2)
            
            db.commit()
            
            return {
                "success": True,
                "total_candidates": len(candidates),
                "message": f"Scores calculated for {len(candidates)} candidates"
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error calculating scores: {str(e)}"
            }
    
    def shortlist_top_candidates(self, db: Session, top_percentage: float = 10.0) -> Dict:
        """Shortlist top percentage of candidates for video submission"""
        try:
            # Get all candidates who completed the quiz, ordered by score
            candidates = db.query(Candidate).filter(
                Candidate.quiz_completed == True,
                Candidate.quiz_percentage.isnot(None)
            ).order_by(desc(Candidate.quiz_percentage)).all()
            
            if not candidates:
                return {
                    "success": False,
                    "message": "No candidates have completed the quiz yet"
                }
            
            # Calculate how many candidates to shortlist
            total_candidates = len(candidates)
            shortlist_count = max(1, int((top_percentage / 100) * total_candidates))
            
            # Get top candidates
            top_candidates = candidates[:shortlist_count]
            
            # Mark them as shortlisted
            for candidate in top_candidates:
                candidate.shortlisted = True
                candidate.shortlisted_at = func.now()
            
            db.commit()
            
            # Send video submission invitations
            video_invitations_sent = 0
            email_errors = []
            
            for candidate in top_candidates:
                try:
                    # Generate video submission link
                    video_link = f"http://{Config.HOST}:{Config.PORT}/video-submission?email={candidate.email}"
                    
                    # Send video submission email
                    email_sent = self.email_service.send_video_submission_invitation(
                        candidate.email,
                        candidate.name,
                        video_link
                    )
                    
                    if email_sent:
                        video_invitations_sent += 1
                    else:
                        email_errors.append(f"Failed to send email to {candidate.email}")
                        
                except Exception as e:
                    email_errors.append(f"Error sending email to {candidate.email}: {str(e)}")
            
            # Send rejection emails to non-shortlisted candidates
            non_shortlisted = candidates[shortlist_count:]
            rejection_emails_sent = 0
            
            for candidate in non_shortlisted:
                try:
                    email_sent = self.email_service.send_rejection_email(
                        candidate.email,
                        candidate.name
                    )
                    
                    if email_sent:
                        rejection_emails_sent += 1
                        
                except Exception as e:
                    email_errors.append(f"Error sending rejection to {candidate.email}: {str(e)}")
            
            return {
                "success": True,
                "total_candidates": total_candidates,
                "shortlisted_count": len(top_candidates),
                "video_invitations_sent": video_invitations_sent,
                "rejection_emails_sent": rejection_emails_sent,
                "email_errors": email_errors,
                "shortlisted_candidates": [
                    {
                        "name": c.name,
                        "email": c.email,
                        "score": c.quiz_score,
                        "percentage": c.quiz_percentage
                    } for c in top_candidates
                ]
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error in shortlisting: {str(e)}"
            }
    
    def get_shortlisting_results(self, db: Session) -> Dict:
        """Get shortlisting results and statistics"""
        try:
            # Get all candidates
            all_candidates = db.query(Candidate).all()
            completed_candidates = db.query(Candidate).filter(Candidate.quiz_completed == True).all()
            shortlisted_candidates = db.query(Candidate).filter(Candidate.shortlisted == True).all()
            
            # Calculate statistics
            total_candidates = len(all_candidates)
            completed_count = len(completed_candidates)
            shortlisted_count = len(shortlisted_candidates)
            
            # Get score distribution
            if completed_candidates:
                scores = [c.quiz_percentage for c in completed_candidates if c.quiz_percentage is not None]
                avg_score = sum(scores) / len(scores) if scores else 0
                max_score = max(scores) if scores else 0
                min_score = min(scores) if scores else 0
            else:
                avg_score = max_score = min_score = 0
            
            return {
                "success": True,
                "statistics": {
                    "total_candidates": total_candidates,
                    "completed_quiz": completed_count,
                    "shortlisted": shortlisted_count,
                    "average_score": round(avg_score, 2),
                    "highest_score": round(max_score, 2),
                    "lowest_score": round(min_score, 2)
                },
                "shortlisted_candidates": [
                    {
                        "name": c.name,
                        "email": c.email,
                        "score": c.quiz_score,
                        "percentage": c.quiz_percentage,
                        "shortlisted_at": c.shortlisted_at.isoformat() if c.shortlisted_at else None
                    } for c in shortlisted_candidates
                ]
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error getting results: {str(e)}"
            }
