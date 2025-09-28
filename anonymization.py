import hashlib
import uuid
from typing import Dict, List, Any
from database import Candidate, QuizResponse, VideoSubmission
from sqlalchemy.orm import Session
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnonymizationService:
    def __init__(self):
        self.anonymization_map = {}
        self.reverse_map = {}
    
    def anonymize_candidate_data(self, candidate: Candidate) -> Dict:
        """
        Anonymize candidate data for external processing
        """
        try:
            # Generate anonymous ID
            anonymous_id = self._generate_anonymous_id(candidate.id)
            
            # Store mapping for later de-anonymization
            self.anonymization_map[candidate.id] = anonymous_id
            self.reverse_map[anonymous_id] = candidate.id
            
            anonymized_data = {
                "anonymous_id": anonymous_id,
                "quiz_score": candidate.quiz_score,
                "video_score": candidate.video_score,
                "final_score": candidate.final_score,
                "quiz_completed": candidate.quiz_completed,
                "shortlisted": candidate.shortlisted,
                "video_submitted": candidate.video_submitted,
                "quiz_completed_at": candidate.quiz_completed_at.isoformat() if candidate.quiz_completed_at else None,
                "video_submitted_at": candidate.video_submitted_at.isoformat() if candidate.video_submitted_at else None,
                "created_at": candidate.created_at.isoformat() if candidate.created_at else None
            }
            
            return anonymized_data
            
        except Exception as e:
            logger.error(f"Error anonymizing candidate data: {str(e)}")
            return {"error": f"Error anonymizing data: {str(e)}"}
    
    def anonymize_quiz_responses(self, quiz_response: QuizResponse) -> Dict:
        """
        Anonymize quiz response data
        """
        try:
            # Get anonymous ID for candidate
            anonymous_id = self.anonymization_map.get(quiz_response.candidate_id)
            if not anonymous_id:
                anonymous_id = self._generate_anonymous_id(quiz_response.candidate_id)
                self.anonymization_map[quiz_response.candidate_id] = anonymous_id
                self.reverse_map[anonymous_id] = quiz_response.candidate_id
            
            # Parse responses
            responses = json.loads(quiz_response.responses) if quiz_response.responses else []
            
            anonymized_data = {
                "anonymous_id": anonymous_id,
                "quiz_id": quiz_response.quiz_id,
                "responses": responses,
                "score": quiz_response.score,
                "submitted_at": quiz_response.submitted_at.isoformat() if quiz_response.submitted_at else None
            }
            
            return anonymized_data
            
        except Exception as e:
            logger.error(f"Error anonymizing quiz responses: {str(e)}")
            return {"error": f"Error anonymizing quiz responses: {str(e)}"}
    
    def anonymize_video_submission(self, video_submission: VideoSubmission) -> Dict:
        """
        Anonymize video submission data
        """
        try:
            # Get anonymous ID for candidate
            anonymous_id = self.anonymization_map.get(video_submission.candidate_id)
            if not anonymous_id:
                anonymous_id = self._generate_anonymous_id(video_submission.candidate_id)
                self.anonymization_map[video_submission.candidate_id] = anonymous_id
                self.reverse_map[anonymous_id] = video_submission.candidate_id
            
            anonymized_data = {
                "anonymous_id": anonymous_id,
                "transcription": video_submission.transcription,
                "score": video_submission.score,
                "feedback": video_submission.feedback,
                "submitted_at": video_submission.submitted_at.isoformat() if video_submission.submitted_at else None,
                "deadline": video_submission.deadline.isoformat() if video_submission.deadline else None
            }
            
            return anonymized_data
            
        except Exception as e:
            logger.error(f"Error anonymizing video submission: {str(e)}")
            return {"error": f"Error anonymizing video submission: {str(e)}"}
    
    def _generate_anonymous_id(self, original_id: int) -> str:
        """
        Generate anonymous ID for original ID
        """
        # Create a hash of the original ID with a salt
        salt = "internship_selection_salt_2024"
        hash_input = f"{original_id}_{salt}"
        hash_value = hashlib.sha256(hash_input.encode()).hexdigest()
        
        # Take first 8 characters and add prefix
        return f"ANON_{hash_value[:8].upper()}"
    
    def deanonymize_id(self, anonymous_id: str) -> int:
        """
        Get original ID from anonymous ID
        """
        return self.reverse_map.get(anonymous_id)
    
    def get_anonymized_candidates_batch(self, db: Session, limit: int = 100) -> List[Dict]:
        """
        Get batch of anonymized candidate data
        """
        try:
            candidates = db.query(Candidate).limit(limit).all()
            anonymized_data = []
            
            for candidate in candidates:
                anonymized_candidate = self.anonymize_candidate_data(candidate)
                if "error" not in anonymized_candidate:
                    anonymized_data.append(anonymized_candidate)
            
            return anonymized_data
            
        except Exception as e:
            logger.error(f"Error getting anonymized candidates batch: {str(e)}")
            return []
    
    def get_anonymized_quiz_responses_batch(self, db: Session, limit: int = 100) -> List[Dict]:
        """
        Get batch of anonymized quiz responses
        """
        try:
            quiz_responses = db.query(QuizResponse).limit(limit).all()
            anonymized_data = []
            
            for response in quiz_responses:
                anonymized_response = self.anonymize_quiz_responses(response)
                if "error" not in anonymized_response:
                    anonymized_data.append(anonymized_response)
            
            return anonymized_data
            
        except Exception as e:
            logger.error(f"Error getting anonymized quiz responses batch: {str(e)}")
            return []
    
    def get_anonymized_video_submissions_batch(self, db: Session, limit: int = 100) -> List[Dict]:
        """
        Get batch of anonymized video submissions
        """
        try:
            video_submissions = db.query(VideoSubmission).limit(limit).all()
            anonymized_data = []
            
            for submission in video_submissions:
                anonymized_submission = self.anonymize_video_submission(submission)
                if "error" not in anonymized_submission:
                    anonymized_data.append(anonymized_submission)
            
            return anonymized_data
            
        except Exception as e:
            logger.error(f"Error getting anonymized video submissions batch: {str(e)}")
            return []
    
    def create_anonymized_dataset(self, db: Session) -> Dict:
        """
        Create complete anonymized dataset for analysis
        """
        try:
            dataset = {
                "candidates": self.get_anonymized_candidates_batch(db),
                "quiz_responses": self.get_anonymized_quiz_responses_batch(db),
                "video_submissions": self.get_anonymized_video_submissions_batch(db),
                "metadata": {
                    "total_candidates": len(self.anonymized_candidates_batch(db)),
                    "total_quiz_responses": len(self.get_anonymized_quiz_responses_batch(db)),
                    "total_video_submissions": len(self.get_anonymized_video_submissions_batch(db)),
                    "anonymization_timestamp": self._get_current_timestamp()
                }
            }
            
            return dataset
            
        except Exception as e:
            logger.error(f"Error creating anonymized dataset: {str(e)}")
            return {"error": f"Error creating dataset: {str(e)}"}
    
    def _get_current_timestamp(self) -> str:
        """
        Get current timestamp
        """
        from datetime import datetime
        return datetime.utcnow().isoformat()
    
    def export_anonymized_data(self, db: Session, format: str = "json") -> Dict:
        """
        Export anonymized data in specified format
        """
        try:
            dataset = self.create_anonymized_dataset(db)
            
            if format.lower() == "csv":
                # Convert to CSV format
                import csv
                import io
                
                output = io.StringIO()
                
                # Write candidates data
                if dataset["candidates"]:
                    writer = csv.DictWriter(output, fieldnames=dataset["candidates"][0].keys())
                    writer.writeheader()
                    writer.writerows(dataset["candidates"])
                
                return {
                    "success": True,
                    "data": output.getvalue(),
                    "format": "csv"
                }
            else:
                return {
                    "success": True,
                    "data": dataset,
                    "format": "json"
                }
                
        except Exception as e:
            logger.error(f"Error exporting anonymized data: {str(e)}")
            return {
                "success": False,
                "error": f"Error exporting data: {str(e)}"
            }
    
    def get_anonymization_report(self) -> Dict:
        """
        Get anonymization report
        """
        try:
            return {
                "total_anonymized": len(self.anonymization_map),
                "anonymization_map": self.anonymization_map,
                "reverse_map": self.reverse_map,
                "status": "active"
            }
            
        except Exception as e:
            logger.error(f"Error getting anonymization report: {str(e)}")
            return {"error": f"Error getting report: {str(e)}"}
    
    def clear_anonymization_maps(self):
        """
        Clear anonymization maps (use with caution)
        """
        self.anonymization_map.clear()
        self.reverse_map.clear()
        logger.info("Anonymization maps cleared")
