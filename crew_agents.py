from typing import Dict, List, Any
import json
from database import Candidate, Quiz, VideoSubmission, AdminSettings
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QuizGenerationTool:
    name: str = "Quiz Generation Tool"
    description: str = "Generate quiz questions based on topic and requirements"
    
    def _run(self, topic: str, additional_info: str, num_questions: int, difficulty: str = "medium") -> str:
        """Generate quiz questions"""
        try:
            from quiz_generator import QuizGenerator
            generator = QuizGenerator()
            result = generator.generate_quiz(topic, additional_info, num_questions, difficulty)
            return json.dumps(result)
        except Exception as e:
            return f"Error generating quiz: {str(e)}"

class VideoGradingTool:
    name: str = "Video Grading Tool"
    description: str = "Grade video submissions based on criteria"
    
    def _run(self, video_url: str, transcription: str, grading_criteria: str) -> str:
        """Grade video submission"""
        try:
            from video_processor import VideoProcessor
            processor = VideoProcessor()
            result = processor.grade_video_submission(None, video_url, transcription, None)
            return json.dumps(result)
        except Exception as e:
            return f"Error grading video: {str(e)}"

class CandidateAnalysisTool:
    name: str = "Candidate Analysis Tool"
    description: str = "Analyze candidate performance and generate insights"
    
    def _run(self, candidate_data: str) -> str:
        """Analyze candidate data"""
        try:
            data = json.loads(candidate_data)
            analysis = {
                "quiz_performance": self._analyze_quiz_performance(data.get("quiz_score", 0)),
                "video_performance": self._analyze_video_performance(data.get("video_score", 0)),
                "overall_assessment": self._generate_overall_assessment(data),
                "recommendations": self._generate_recommendations(data)
            }
            return json.dumps(analysis)
        except Exception as e:
            return f"Error analyzing candidate: {str(e)}"
    
    def _analyze_quiz_performance(self, score: float) -> Dict:
        """Analyze quiz performance"""
        if score >= 90:
            return {"level": "Excellent", "description": "Outstanding performance"}
        elif score >= 80:
            return {"level": "Good", "description": "Above average performance"}
        elif score >= 70:
            return {"level": "Average", "description": "Satisfactory performance"}
        else:
            return {"level": "Below Average", "description": "Needs improvement"}
    
    def _analyze_video_performance(self, score: float) -> Dict:
        """Analyze video performance"""
        if score >= 85:
            return {"level": "Excellent", "description": "Exceptional communication skills"}
        elif score >= 70:
            return {"level": "Good", "description": "Good communication skills"}
        elif score >= 55:
            return {"level": "Average", "description": "Adequate communication skills"}
        else:
            return {"level": "Below Average", "description": "Communication needs improvement"}
    
    def _generate_overall_assessment(self, data: Dict) -> str:
        """Generate overall assessment"""
        quiz_score = data.get("quiz_score", 0)
        video_score = data.get("video_score", 0)
        
        if quiz_score >= 80 and video_score >= 70:
            return "Strong candidate with excellent technical and communication skills"
        elif quiz_score >= 70 and video_score >= 60:
            return "Good candidate with solid technical and communication abilities"
        elif quiz_score >= 60 or video_score >= 50:
            return "Average candidate with room for improvement"
        else:
            return "Candidate needs significant improvement in technical and communication skills"
    
    def _generate_recommendations(self, data: Dict) -> List[str]:
        """Generate recommendations"""
        recommendations = []
        quiz_score = data.get("quiz_score", 0)
        video_score = data.get("video_score", 0)
        
        if quiz_score < 70:
            recommendations.append("Consider additional technical training")
        if video_score < 60:
            recommendations.append("Improve communication and presentation skills")
        if quiz_score >= 80 and video_score >= 70:
            recommendations.append("Strong candidate - consider for advanced roles")
        
        return recommendations

class SelectionCoordinator:
    def __init__(self):
        self.quiz_generation_tool = QuizGenerationTool()
        self.video_grading_tool = VideoGradingTool()
        self.candidate_analysis_tool = CandidateAnalysisTool()
    
    def generate_quiz_workflow(self, topic: str, additional_info: str, num_questions: int, difficulty: str = "medium") -> Dict:
        """Execute quiz generation workflow"""
        try:
            result = self.quiz_generation_tool._run(topic, additional_info, num_questions, difficulty)
            return {
                "success": True,
                "result": result,
                "workflow": "quiz_generation"
            }
        except Exception as e:
            logger.error(f"Error in quiz generation workflow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "workflow": "quiz_generation"
            }
    
    def grade_video_workflow(self, video_url: str, transcription: str, grading_criteria: str) -> Dict:
        """Execute video grading workflow"""
        try:
            result = self.video_grading_tool._run(video_url, transcription, grading_criteria)
            return {
                "success": True,
                "result": result,
                "workflow": "video_grading"
            }
        except Exception as e:
            logger.error(f"Error in video grading workflow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "workflow": "video_grading"
            }
    
    def analyze_candidate_workflow(self, candidate_data: Dict) -> Dict:
        """Execute candidate analysis workflow"""
        try:
            result = self.candidate_analysis_tool._run(json.dumps(candidate_data))
            return {
                "success": True,
                "result": result,
                "workflow": "candidate_analysis"
            }
        except Exception as e:
            logger.error(f"Error in candidate analysis workflow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "workflow": "candidate_analysis"
            }
    
    def run_complete_workflow(self, workflow_type: str, data: Dict) -> Dict:
        """Run complete workflow based on type"""
        try:
            if workflow_type == "quiz_generation":
                return self.generate_quiz_workflow(
                    data.get("topic", ""),
                    data.get("additional_info", ""),
                    data.get("num_questions", 10),
                    data.get("difficulty", "medium")
                )
            elif workflow_type == "video_grading":
                return self.grade_video_workflow(
                    data.get("video_url", ""),
                    data.get("transcription", ""),
                    data.get("grading_criteria", "")
                )
            elif workflow_type == "candidate_analysis":
                return self.analyze_candidate_workflow(data)
            else:
                return {
                    "success": False,
                    "error": f"Unknown workflow type: {workflow_type}"
                }
        except Exception as e:
            logger.error(f"Error running workflow {workflow_type}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "workflow": workflow_type
            }