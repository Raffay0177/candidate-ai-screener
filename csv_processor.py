import pandas as pd
import csv
from typing import List, Dict
from database import Candidate, SessionLocal
from email_service import EmailService
import uuid
import hashlib

class CSVProcessor:
    def __init__(self):
        self.db = SessionLocal()
        self.email_service = EmailService()
    
    def process_candidates_csv(self, csv_file_path: str) -> Dict:
        """
        Process CSV file with candidate data and send quiz invitations
        """
        try:
            # Read CSV file
            df = pd.read_csv(csv_file_path)
            
            # Validate required columns
            required_columns = ['name', 'email']
            if not all(col in df.columns for col in required_columns):
                return {
                    "success": False,
                    "message": f"CSV must contain columns: {required_columns}"
                }
            
            processed_candidates = []
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # Create candidate record
                    candidate = Candidate(
                        name=row['name'].strip(),
                        email=row['email'].strip().lower()
                    )
                    
                    # Check if candidate already exists
                    existing = self.db.query(Candidate).filter(
                        Candidate.email == candidate.email
                    ).first()
                    
                    if existing:
                        errors.append(f"Email {candidate.email} already exists")
                        continue
                    
                    self.db.add(candidate)
                    self.db.commit()
                    
                    # Generate unique quiz link
                    quiz_link = self._generate_quiz_link(candidate.id)
                    
                    # Add candidate to processed list (email is optional)
                    processed_candidates.append({
                        "name": candidate.name,
                        "email": candidate.email,
                        "quiz_link": quiz_link
                    })
                    
                    # Try to send email (optional)
                    try:
                        email_sent = self.email_service.send_quiz_invitation(
                            candidate.email,
                            candidate.name,
                            quiz_link
                        )
                        if not email_sent:
                            errors.append(f"Email not sent to {candidate.email}")
                    except Exception as email_error:
                        errors.append(f"Email not sent to {candidate.email}: {str(email_error)}")
                        
                except Exception as e:
                    errors.append(f"Error processing row {index + 1}: {str(e)}")
            
            return {
                "success": True,
                "processed_count": len(processed_candidates),
                "error_count": len(errors),
                "candidates": processed_candidates,
                "errors": errors
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error processing CSV: {str(e)}"
            }
        finally:
            self.db.close()
    
    def _generate_quiz_link(self, candidate_id: int) -> str:
        """
        Generate unique quiz link for candidate
        """
        # Create a unique token
        token = hashlib.sha256(f"{candidate_id}{uuid.uuid4()}".encode()).hexdigest()
        
        # Store token in database (you might want to add a tokens table)
        # For now, we'll use the candidate ID in the URL
        return f"/quiz/{candidate_id}/{token[:16]}"
    
    def get_candidate_by_id(self, candidate_id: int) -> Candidate:
        """
        Get candidate by ID
        """
        return self.db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    def get_all_candidates(self) -> List[Candidate]:
        """
        Get all candidates
        """
        return self.db.query(Candidate).all()
    
    def get_candidates_by_status(self, quiz_completed: bool = None, shortlisted: bool = None) -> List[Candidate]:
        """
        Get candidates filtered by status
        """
        query = self.db.query(Candidate)
        
        if quiz_completed is not None:
            query = query.filter(Candidate.quiz_completed == quiz_completed)
        
        if shortlisted is not None:
            query = query.filter(Candidate.shortlisted == shortlisted)
        
        return query.all()
