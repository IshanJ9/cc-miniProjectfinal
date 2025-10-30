import json
import boto3
import os
from typing import Dict, List, Any
import uuid
from datetime import datetime

# Initialize AWS services
dynamodb = boto3.resource('dynamodb')
interviews_table = dynamodb.Table('InterviewBuddy-Interviews')

def generate_questions_with_gemini(job_title: str, company: str, resume_summary: str) -> List[Dict[str, str]]:
    """Mock question generation - returns demo questions instantly"""
    # Return mock interview questions (no Gemini API needed)
    return [
        {
            "question_number": 1,
            "question": f"Tell me about yourself and why you're interested in the {job_title} position{' at ' + company if company else ''}.",
            "difficulty": "easy",
            "type": "behavioral"
        },
        {
            "question_number": 2,
            "question": f"What relevant experience and skills do you have for a {job_title} role?",
            "difficulty": "easy",
            "type": "behavioral"
        },
        {
            "question_number": 3,
            "question": "Describe a challenging project you've worked on. What was your role and how did you overcome obstacles?",
            "difficulty": "medium",
            "type": "behavioral"
        },
        {
            "question_number": 4,
            "question": "Can you walk me through your problem-solving process when faced with a difficult technical challenge?",
            "difficulty": "medium",
            "type": "technical"
        },
        {
            "question_number": 5,
            "question": f"How do you stay current with industry trends and best practices in the {job_title.split()[0] if job_title else 'technology'} field?",
            "difficulty": "medium",
            "type": "technical"
        },
        {
            "question_number": 6,
            "question": "Tell me about a time when you had to work with a difficult team member. How did you handle the situation?",
            "difficulty": "hard",
            "type": "behavioral"
        },
        {
            "question_number": 7,
            "question": "Where do you see yourself in 3-5 years, and how does this role align with your career goals?",
            "difficulty": "medium",
            "type": "behavioral"
        }
    ]

def save_interview_session(user_id: str, job_title: str, company: str, questions: List[Dict]) -> str:
    """Save interview session to DynamoDB"""
    try:
        interview_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        interviews_table.put_item(
            Item={
                'interviewId': interview_id,
                'userId': user_id,
                'type': 'practice_interview',
                'jobTitle': job_title,
                'company': company or 'Not specified',
                'questions': questions,
                'answers': {},
                'feedback': {},
                'scores': {},
                'status': 'in_progress',
                'timestamp': timestamp,
                'ttl': int(datetime.utcnow().timestamp()) + (90 * 24 * 60 * 60)  # 90 days
            }
        )
        
        return interview_id
    except Exception as e:
        print(f"Error saving interview session: {str(e)}")
        raise

def lambda_handler(event, context):
    """Main Lambda handler"""
    
    # CORS headers
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'POST,OPTIONS'
    }
    
    # Handle OPTIONS request for CORS
    if event.get('httpMethod') == 'OPTIONS' or event.get('requestContext', {}).get('http', {}).get('method') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({'message': 'CORS preflight'})
        }
    
    try:
        # Parse request - handle both API Gateway and Function URL formats
        if isinstance(event.get('body'), str):
            body = json.loads(event.get('body', '{}'))
        else:
            body = event.get('body', event)
            
        user_id = body.get('userId')
        job_title = body.get('jobTitle', 'Software Engineer')
        company = body.get('company', '')
        resume_summary = body.get('resumeSummary', '')
        
        print(f"Generating questions: userId={user_id}, jobTitle={job_title}, company={company}")
        
        if not user_id or not job_title:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'error': 'Missing required parameters: userId and jobTitle'})
            }
        
        # Generate personalized questions
        questions = generate_questions_with_gemini(job_title, company, resume_summary)
        print(f"Generated {len(questions)} questions")
        
        # Save interview session
        interview_id = save_interview_session(user_id, job_title, company, questions)
        print(f"Saved interview session with ID: {interview_id}")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'interviewId': interview_id,
                'questions': questions,
                'message': 'Interview session created successfully'
            })
        }
    
    except Exception as e:
        print(f"Error in lambda_handler: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }
