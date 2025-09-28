from sqlalchemy.orm import Session
from typing import List, Dict, Tuple
from database import Candidate, QuizResponse, VideoSubmission, AdminSettings
import json
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScoringSystem:
    def __init__(self):
        pass
    
    def calculate_final_scores(self, db: Session) -> Dict:
        """
        Calculate final scores for all candidates
        """
        try:
            candidates = db.query(Candidate).all()
            results = {
                "success": True,
                "processed": 0,
                "errors": []
            }
            
            for candidate in candidates:
                try:
                    final_score = self._calculate_candidate_final_score(candidate, db)
                    candidate.final_score = final_score
                    results["processed"] += 1
                except Exception as e:
                    error_msg = f"Error calculating score for candidate {candidate.id}: {str(e)}"
                    results["errors"].append(error_msg)
                    logger.error(error_msg)
            
            db.commit()
            return results
            
        except Exception as e:
            logger.error(f"Error calculating final scores: {str(e)}")
            return {
                "success": False,
                "message": f"Error calculating final scores: {str(e)}"
            }
    
    def _calculate_candidate_final_score(self, candidate: Candidate, db: Session) -> float:
        """
        Calculate final score for a single candidate
        """
        quiz_score = candidate.quiz_score or 0
        video_score = candidate.video_score or 0
        
        # Get admin settings for weight configuration
        admin_settings = db.query(AdminSettings).first()
        
        if admin_settings:
            # Use configured weights if available
            quiz_weight = getattr(admin_settings, 'quiz_weight', 0.6)
            video_weight = getattr(admin_settings, 'video_weight', 0.4)
        else:
            # Default weights: 60% quiz, 40% video
            quiz_weight = 0.6
            video_weight = 0.4
        
        # Calculate weighted final score
        if candidate.video_submitted:
            final_score = (quiz_score * quiz_weight) + (video_score * video_weight)
        else:
            # If no video submitted, use only quiz score
            final_score = quiz_score
        
        return round(final_score, 2)
    
    def generate_portfolio(self, candidate: Candidate, db: Session) -> Dict:
        """
        Generate portfolio for a candidate
        """
        try:
            portfolio = {
                "candidate_id": candidate.id,
                "name": candidate.name,
                "email": candidate.email,
                "quiz_score": candidate.quiz_score,
                "video_score": candidate.video_score,
                "final_score": candidate.final_score,
                "quiz_completed_at": candidate.quiz_completed_at.isoformat() if candidate.quiz_completed_at else None,
                "video_submitted_at": candidate.video_submitted_at.isoformat() if candidate.video_submitted_at else None,
                "shortlisted": candidate.shortlisted,
                "status": self._get_candidate_status(candidate)
            }
            
            # Add quiz details if available
            if candidate.quiz_completed:
                quiz_response = db.query(QuizResponse).filter(
                    QuizResponse.candidate_id == candidate.id
                ).first()
                
                if quiz_response:
                    portfolio["quiz_details"] = {
                        "responses": json.loads(quiz_response.responses),
                        "submitted_at": quiz_response.submitted_at.isoformat()
                    }
            
            # Add video details if available
            if candidate.video_submitted:
                video_submission = db.query(VideoSubmission).filter(
                    VideoSubmission.candidate_id == candidate.id
                ).first()
                
                if video_submission:
                    portfolio["video_details"] = {
                        "video_url": video_submission.video_url,
                        "transcription": video_submission.transcription,
                        "feedback": video_submission.feedback,
                        "submitted_at": video_submission.submitted_at.isoformat()
                    }
            
            return portfolio
            
        except Exception as e:
            logger.error(f"Error generating portfolio for candidate {candidate.id}: {str(e)}")
            return {
                "error": f"Error generating portfolio: {str(e)}"
            }
    
    def _get_candidate_status(self, candidate: Candidate) -> str:
        """
        Get candidate status based on their progress
        """
        if candidate.video_submitted:
            return "Video Submitted"
        elif candidate.shortlisted:
            return "Shortlisted"
        elif candidate.quiz_completed:
            return "Quiz Completed"
        else:
            return "Pending"
    
    def get_shortlist_candidates(self, db: Session, percentage: float = 10.0) -> List[Candidate]:
        """
        Get candidates for shortlisting based on quiz scores
        """
        try:
            # Get all candidates who completed the quiz
            candidates = db.query(Candidate).filter(
                Candidate.quiz_completed == True
            ).order_by(Candidate.quiz_score.desc()).all()
            
            if not candidates:
                return []
            
            # Calculate number to shortlist
            num_to_shortlist = max(1, int(len(candidates) * percentage / 100))
            
            return candidates[:num_to_shortlist]
            
        except Exception as e:
            logger.error(f"Error getting shortlist candidates: {str(e)}")
            return []
    
    def get_top_performers(self, db: Session, limit: int = 10) -> List[Dict]:
        """
        Get top performing candidates
        """
        try:
            candidates = db.query(Candidate).filter(
                Candidate.quiz_completed == True
            ).order_by(Candidate.final_score.desc()).limit(limit).all()
            
            performers = []
            for candidate in candidates:
                portfolio = self.generate_portfolio(candidate, db)
                performers.append(portfolio)
            
            return performers
            
        except Exception as e:
            logger.error(f"Error getting top performers: {str(e)}")
            return []
    
    def get_analytics_summary(self, db: Session) -> Dict:
        """
        Get analytics summary for the selection process
        """
        try:
            total_candidates = db.query(Candidate).count()
            quiz_completed = db.query(Candidate).filter(Candidate.quiz_completed == True).count()
            shortlisted = db.query(Candidate).filter(Candidate.shortlisted == True).count()
            video_submitted = db.query(Candidate).filter(Candidate.video_submitted == True).count()
            
            # Calculate averages
            avg_quiz_score = db.query(Candidate).filter(
                Candidate.quiz_completed == True
            ).with_entities(
                db.func.avg(Candidate.quiz_score)
            ).scalar() or 0
            
            avg_video_score = db.query(Candidate).filter(
                Candidate.video_submitted == True
            ).with_entities(
                db.func.avg(Candidate.video_score)
            ).scalar() or 0
            
            avg_final_score = db.query(Candidate).filter(
                Candidate.quiz_completed == True
            ).with_entities(
                db.func.avg(Candidate.final_score)
            ).scalar() or 0
            
            return {
                "total_candidates": total_candidates,
                "quiz_completed": quiz_completed,
                "shortlisted": shortlisted,
                "video_submitted": video_submitted,
                "completion_rate": (quiz_completed / total_candidates * 100) if total_candidates > 0 else 0,
                "shortlist_rate": (shortlisted / quiz_completed * 100) if quiz_completed > 0 else 0,
                "video_submission_rate": (video_submitted / shortlisted * 100) if shortlisted > 0 else 0,
                "average_quiz_score": round(avg_quiz_score, 2),
                "average_video_score": round(avg_video_score, 2),
                "average_final_score": round(avg_final_score, 2)
            }
            
        except Exception as e:
            logger.error(f"Error getting analytics summary: {str(e)}")
            return {
                "error": f"Error getting analytics: {str(e)}"
            }
    
    def export_candidates_data(self, db: Session, format: str = "json") -> Dict:
        """
        Export candidates data in specified format
        """
        try:
            candidates = db.query(Candidate).all()
            data = []
            
            for candidate in candidates:
                portfolio = self.generate_portfolio(candidate, db)
                data.append(portfolio)
            
            if format.lower() == "csv":
                # Convert to CSV format
                import csv
                import io
                
                output = io.StringIO()
                if data:
                    writer = csv.DictWriter(output, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
                
                return {
                    "success": True,
                    "data": output.getvalue(),
                    "format": "csv"
                }
            else:
                return {
                    "success": True,
                    "data": data,
                    "format": "json"
                }
                
        except Exception as e:
            logger.error(f"Error exporting candidates data: {str(e)}")
            return {
                "success": False,
                "error": f"Error exporting data: {str(e)}"
            }
