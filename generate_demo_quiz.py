#!/usr/bin/env python3
"""
Generate a demo quiz using OpenAI API
"""
import openai
import json
from config import Config

def generate_demo_quiz():
    """Generate a demo quiz about Data Structures and Algorithms"""
    
    # Initialize OpenAI client
    client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
    
    # Quiz generation prompt
    prompt = """
    Generate a quiz about Data Structures and Algorithms with the following specifications:
    - Topic: Data Structures and Algorithms (DSA)
    - Difficulty: Medium
    - Number of questions: 5
    - Format: Multiple Choice Questions (MCQ)
    - Each question should have 4 options (A, B, C, D)
    - Include the correct answer for each question
    - Make questions practical and relevant to DSA concepts
    
    Format the output as JSON with the following structure:
    {
        "topic": "Data Structures and Algorithms",
        "difficulty": "medium",
        "num_questions": 5,
        "questions": [
            {
                "question": "Question text here",
                "options": {
                    "A": "Option A",
                    "B": "Option B", 
                    "C": "Option C",
                    "D": "Option D"
                },
                "correct_answer": "A",
                "explanation": "Brief explanation of why this is correct"
            }
        ]
    }
    """
    
    try:
        print("🤖 Generating demo quiz using OpenAI...")
        print("📝 Topic: Data Structures and Algorithms")
        print("🎯 Difficulty: Medium")
        print("❓ Questions: 5 MCQs")
        print("⏳ Please wait...\n")
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert computer science educator specializing in Data Structures and Algorithms."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        # Extract the generated content
        quiz_content = response.choices[0].message.content
        
        print("✅ Quiz generated successfully!")
        print("=" * 60)
        print("📋 DEMO QUIZ: DATA STRUCTURES AND ALGORITHMS")
        print("=" * 60)
        print(quiz_content)
        print("=" * 60)
        
        # Try to parse as JSON to validate
        try:
            quiz_json = json.loads(quiz_content)
            print(f"\n🎯 Quiz Summary:")
            print(f"   Topic: {quiz_json.get('topic', 'N/A')}")
            print(f"   Difficulty: {quiz_json.get('difficulty', 'N/A')}")
            print(f"   Questions: {len(quiz_json.get('questions', []))}")
            print(f"   Format: Multiple Choice Questions")
        except json.JSONDecodeError:
            print("\n⚠️  Note: Quiz generated but not in JSON format")
        
        return quiz_content
        
    except Exception as e:
        print(f"❌ Error generating quiz: {str(e)}")
        return None

if __name__ == "__main__":
    generate_demo_quiz()
