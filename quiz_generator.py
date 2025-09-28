import json
import openai
from typing import List, Dict, Any
from database import Quiz, SessionLocal
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QuizGenerator:
    def __init__(self):
        openai.api_key = Config.OPENAI_API_KEY
        self.db = SessionLocal()
    
    def generate_quiz(self, topic: str, additional_info: str, num_questions: int, difficulty: str = "medium") -> Dict:
        """
        Generate quiz questions using OpenAI
        """
        try:
            # Create prompt for quiz generation
            prompt = self._create_quiz_prompt(topic, additional_info, num_questions, difficulty)
            
            # Generate quiz using OpenAI
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert quiz generator. Generate high-quality, fair, and educational quiz questions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            # Parse the response
            quiz_content = response.choices[0].message.content
            
            # Parse JSON response
            try:
                quiz_data = json.loads(quiz_content)
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract questions manually
                quiz_data = self._parse_quiz_content(quiz_content, num_questions)
            
            # Save quiz to database
            quiz = Quiz(
                topic=topic,
                additional_info=additional_info,
                number_of_questions=num_questions,
                time_limit_minutes=num_questions * 2,  # 2 minutes per question
                questions=json.dumps(quiz_data)
            )
            
            self.db.add(quiz)
            self.db.commit()
            
            return {
                "success": True,
                "quiz_id": quiz.id,
                "questions": quiz_data,
                "time_limit": quiz.time_limit_minutes
            }
            
        except Exception as e:
            logger.error(f"Error generating quiz: {str(e)}")
            return {
                "success": False,
                "message": f"Error generating quiz: {str(e)}"
            }
        finally:
            self.db.close()
    
    def _create_quiz_prompt(self, topic: str, additional_info: str, num_questions: int, difficulty: str) -> str:
        """
        Create prompt for quiz generation
        """
        prompt = f"""
        Generate a quiz with {num_questions} questions on the topic: "{topic}"
        
        Additional Information: {additional_info}
        
        Difficulty Level: {difficulty}
        
        Please generate questions in the following JSON format:
        {{
            "questions": [
                {{
                    "id": 1,
                    "question": "Question text here",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correct_answer": 0,
                    "explanation": "Brief explanation of the correct answer"
                }}
            ]
        }}
        
        Requirements:
        1. Each question should have exactly 4 options (A, B, C, D)
        2. correct_answer should be the index (0-3) of the correct option
        3. Questions should be clear and unambiguous
        4. Avoid trick questions
        5. Include a brief explanation for each correct answer
        6. Make sure the questions are relevant to the topic and additional information provided
        7. Vary the difficulty within the specified level
        8. Each question should be worth 1 mark
        
        Return only the JSON response, no additional text.
        """
        
        return prompt
    
    def _parse_quiz_content(self, content: str, num_questions: int) -> Dict:
        """
        Parse quiz content if JSON parsing fails
        """
        # This is a fallback method to extract questions from text
        # In a real implementation, you might want to use more sophisticated parsing
        questions = []
        
        # Simple extraction logic (this would need to be more robust)
        lines = content.split('\n')
        current_question = None
        
        for line in lines:
            line = line.strip()
            if line.startswith('Q') or line.startswith('Question'):
                if current_question:
                    questions.append(current_question)
                current_question = {
                    "id": len(questions) + 1,
                    "question": line,
                    "options": [],
                    "correct_answer": 0,
                    "explanation": ""
                }
            elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                if current_question:
                    current_question["options"].append(line[2:].strip())
        
        if current_question:
            questions.append(current_question)
        
        return {"questions": questions[:num_questions]}
    
    def get_quiz(self, quiz_id: int) -> Quiz:
        """
        Get quiz by ID
        """
        return self.db.query(Quiz).filter(Quiz.id == quiz_id).first()
    
    def get_active_quiz(self) -> Quiz:
        """
        Get the currently active quiz
        """
        return self.db.query(Quiz).filter(Quiz.is_active == True).first()
    
    def deactivate_quiz(self, quiz_id: int) -> bool:
        """
        Deactivate a quiz
        """
        try:
            quiz = self.db.query(Quiz).filter(Quiz.id == quiz_id).first()
            if quiz:
                quiz.is_active = False
                self.db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error deactivating quiz: {str(e)}")
            return False
        finally:
            self.db.close()
    
    def grade_quiz_response(self, quiz_id: int, responses: List[int]) -> Dict:
        """
        Grade a quiz response
        """
        try:
            quiz = self.get_quiz(quiz_id)
            if not quiz:
                return {"success": False, "message": "Quiz not found"}
            
            questions = json.loads(quiz.questions)
            score = 0
            total_questions = len(questions["questions"])
            
            for i, question in enumerate(questions["questions"]):
                if i < len(responses) and responses[i] == question["correct_answer"]:
                    score += 1
            
            return {
                "success": True,
                "score": score,
                "total_questions": total_questions,
                "percentage": (score / total_questions) * 100
            }
            
        except Exception as e:
            logger.error(f"Error grading quiz: {str(e)}")
            return {
                "success": False,
                "message": f"Error grading quiz: {str(e)}"
            }
