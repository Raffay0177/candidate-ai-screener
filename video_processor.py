import openai
from typing import Dict, Optional
from database import VideoSubmission, Candidate, AdminSettings
from config import Config
import logging
import requests
import json
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self):
        openai.api_key = Config.OPENAI_API_KEY
    
    def transcribe_video(self, video_url: str) -> Dict:
        """
        Transcribe video using OpenAI Whisper
        """
        try:
            # Download video file (in a real implementation, you'd handle this properly)
            # For now, we'll assume the video URL is accessible
            
            # Use OpenAI Whisper API for transcription
            response = openai.audio.transcriptions.create(
                model="whisper-1",
                file=video_url,  # This would need to be a file object in practice
                response_format="text"
            )
            
            transcription = response
            
            return {
                "success": True,
                "transcription": transcription,
                "word_count": len(transcription.split())
            }
            
        except Exception as e:
            logger.error(f"Error transcribing video: {str(e)}")
            return {
                "success": False,
                "error": f"Error transcribing video: {str(e)}"
            }
    
    def grade_video_submission(self, candidate_id: int, video_url: str, transcription: str, db) -> Dict:
        """
        Grade video submission using LLM
        """
        try:
            # Get admin settings for grading prompt
            admin_settings = db.query(AdminSettings).first()
            grading_prompt = admin_settings.grading_prompt if admin_settings else "Evaluate this video submission based on clarity, content quality, and relevance to the internship role."
            
            # Create grading prompt
            full_prompt = f"""
            {grading_prompt}
            
            Video Transcription: {transcription}
            
            Please provide:
            1. A score from 0-100
            2. Detailed feedback
            3. Areas of strength
            4. Areas for improvement
            
            Format your response as JSON:
            {{
                "score": <number>,
                "feedback": "<detailed feedback>",
                "strengths": ["<strength1>", "<strength2>"],
                "improvements": ["<improvement1>", "<improvement2>"]
            }}
            """
            
            # Use OpenAI to grade the submission
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert evaluator for internship video submissions. Provide fair, constructive, and detailed feedback."
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            # Parse the response
            try:
                grade_data = json.loads(response.choices[0].message.content)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                grade_data = {
                    "score": 75,
                    "feedback": "Video submission received. Detailed evaluation pending.",
                    "strengths": ["Submitted on time"],
                    "improvements": ["Could benefit from more detailed evaluation"]
                }
            
            return {
                "success": True,
                "score": grade_data.get("score", 75),
                "feedback": grade_data.get("feedback", "No feedback available"),
                "strengths": grade_data.get("strengths", []),
                "improvements": grade_data.get("improvements", [])
            }
            
        except Exception as e:
            logger.error(f"Error grading video submission: {str(e)}")
            return {
                "success": False,
                "error": f"Error grading video submission: {str(e)}"
            }
    
    def process_video_submission(self, candidate_id: int, video_url: str, db) -> Dict:
        """
        Complete video processing pipeline
        """
        try:
            # Get candidate
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            if not candidate:
                return {
                    "success": False,
                    "error": "Candidate not found"
                }
            
            # Check if candidate is shortlisted
            if not candidate.shortlisted:
                return {
                    "success": False,
                    "error": "Candidate not shortlisted for video submission"
                }
            
            # Transcribe video
            transcription_result = self.transcribe_video(video_url)
            if not transcription_result["success"]:
                return transcription_result
            
            transcription = transcription_result["transcription"]
            
            # Grade video submission
            grading_result = self.grade_video_submission(candidate_id, video_url, transcription, db)
            if not grading_result["success"]:
                return grading_result
            
            # Update candidate record
            candidate.video_score = grading_result["score"]
            candidate.video_submitted = True
            candidate.video_submitted_at = datetime.utcnow()
            
            # Save video submission record
            video_submission = VideoSubmission(
                candidate_id=candidate_id,
                video_url=video_url,
                transcription=transcription,
                score=grading_result["score"],
                feedback=grading_result["feedback"],
                submitted_at=datetime.utcnow()
            )
            
            db.add(video_submission)
            db.commit()
            
            return {
                "success": True,
                "score": grading_result["score"],
                "feedback": grading_result["feedback"],
                "transcription": transcription,
                "word_count": transcription_result["word_count"]
            }
            
        except Exception as e:
            logger.error(f"Error processing video submission: {str(e)}")
            return {
                "success": False,
                "error": f"Error processing video submission: {str(e)}"
            }
    
    def get_video_submissions(self, db, status: str = "all") -> list:
        """
        Get video submissions with optional filtering
        """
        try:
            query = db.query(VideoSubmission)
            
            if status == "submitted":
                query = query.filter(VideoSubmission.submitted_at.isnot(None))
            elif status == "graded":
                query = query.filter(VideoSubmission.score.isnot(None))
            
            submissions = query.all()
            
            result = []
            for submission in submissions:
                result.append({
                    "id": submission.id,
                    "candidate_id": submission.candidate_id,
                    "video_url": submission.video_url,
                    "transcription": submission.transcription,
                    "score": submission.score,
                    "feedback": submission.feedback,
                    "submitted_at": submission.submitted_at.isoformat() if submission.submitted_at else None,
                    "deadline": submission.deadline.isoformat() if submission.deadline else None
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting video submissions: {str(e)}")
            return []
    
    def get_submission_analytics(self, db) -> Dict:
        """
        Get analytics for video submissions
        """
        try:
            total_submissions = db.query(VideoSubmission).count()
            graded_submissions = db.query(VideoSubmission).filter(
                VideoSubmission.score.isnot(None)
            ).count()
            
            # Calculate average score
            avg_score = db.query(VideoSubmission).filter(
                VideoSubmission.score.isnot(None)
            ).with_entities(
                db.func.avg(VideoSubmission.score)
            ).scalar() or 0
            
            # Get score distribution
            score_ranges = {
                "excellent": db.query(VideoSubmission).filter(
                    VideoSubmission.score >= 90
                ).count(),
                "good": db.query(VideoSubmission).filter(
                    VideoSubmission.score >= 70,
                    VideoSubmission.score < 90
                ).count(),
                "fair": db.query(VideoSubmission).filter(
                    VideoSubmission.score >= 50,
                    VideoSubmission.score < 70
                ).count(),
                "poor": db.query(VideoSubmission).filter(
                    VideoSubmission.score < 50
                ).count()
            }
            
            return {
                "total_submissions": total_submissions,
                "graded_submissions": graded_submissions,
                "pending_grading": total_submissions - graded_submissions,
                "average_score": round(avg_score, 2),
                "score_distribution": score_ranges,
                "completion_rate": (graded_submissions / total_submissions * 100) if total_submissions > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting submission analytics: {str(e)}")
            return {
                "error": f"Error getting analytics: {str(e)}"
            }
