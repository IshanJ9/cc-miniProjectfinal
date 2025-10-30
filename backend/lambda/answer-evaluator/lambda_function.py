import json
import boto3
import os
from typing import Dict, Any
from datetime import datetime

# Initialize AWS services
dynamodb = boto3.resource('dynamodb')
interviews_table = dynamodb.Table('InterviewBuddy-Interviews')

def evaluate_answer_with_gemini(question: str, user_answer: str, job_title: str) -> Dict[str, Any]:
    """Mock answer evaluation - returns demo feedback instantly"""
    # Determine score based on answer length (simple heuristic for demo)
    answer_length = len(user_answer.strip())
    if answer_length < 50:
        score = 5
        feedback_text = "Your answer is quite brief. Try to provide more detailed examples and expand on your experience."
    elif answer_length < 150:
        score = 7
        feedback_text = "Good answer! You provided relevant information. Consider adding specific metrics or outcomes to strengthen your response."
    else:
        score = 8
        feedback_text = "Excellent answer! You provided detailed and comprehensive information. Well done!"
    
    # Return mock evaluation data
    return {
        "score": score,
        "strengths": [
            "Clear communication" if answer_length > 50 else "Attempted to answer",
            "Relevant to the question" if "experience" in user_answer.lower() or "project" in user_answer.lower() else "On topic",
            "Professional tone" if answer_length > 100 else "Concise"
        ],
        "areas_for_improvement": [
            "Add more specific examples from your experience",
            "Include quantifiable achievements or metrics",
            "Elaborate on the impact of your actions"
        ][:2 if score >= 7 else 3],
        "suggested_better_answer": f"When answering '{question[:80]}...', consider structuring your response using the STAR method (Situation, Task, Action, Result). Start by describing a specific situation, explain the task or challenge, detail the actions you took, and conclude with measurable results. For example, you might say: 'In my previous role as a {job_title}, I faced [specific challenge]. I took [specific actions], which resulted in [quantifiable outcome like 30% improvement].'",
        "feedback": feedback_text
    }

def save_answer_and_feedback(interview_id: str, user_id: str, question_number: int, answer: str, evaluation: Dict[str, Any]):
    """Save answer and feedback to DynamoDB"""
    try:
        # Get the current interview item
        response = interviews_table.get_item(
            Key={
                'interviewId': interview_id,
                'userId': user_id
            }
        )
        
        if 'Item' not in response:
            raise ValueError(f"Interview {interview_id} not found")
        
        item = response['Item']
        
        # Update with new answer and feedback
        if 'answers' not in item:
            item['answers'] = {}
        if 'feedback' not in item:
            item['feedback'] = {}
        if 'scores' not in item:
            item['scores'] = {}
        
        question_key = f"q{question_number}"
        item['answers'][question_key] = answer
        item['feedback'][question_key] = evaluation
        item['scores'][question_key] = evaluation.get('score', 0)
        
        # Calculate overall score
        scores = [v for v in item['scores'].values() if isinstance(v, (int, float))]
        if scores:
            item['overall_score'] = sum(scores) / len(scores)
        
        # Save updated item
        interviews_table.put_item(Item=item)
        
    except Exception as e:
        print(f"Error saving feedback: {str(e)}")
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
            
        interview_id = body.get('interviewId')
        user_id = body.get('userId')
        question = body.get('question')
        user_answer = body.get('answer')
        question_number = body.get('questionNumber')
        job_title = body.get('jobTitle', 'Software Engineer')
        
        print(f"Evaluating answer: interviewId={interview_id}, questionNumber={question_number}")
        
        if not all([interview_id, user_id, question, user_answer, question_number]):
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'error': 'Missing required parameters'})
            }
        
        # Evaluate answer with mock evaluation
        evaluation = evaluate_answer_with_gemini(question, user_answer, job_title)
        print(f"Evaluation complete: score={evaluation['score']}")
        
        # Save answer and feedback
        save_answer_and_feedback(interview_id, user_id, question_number, user_answer, evaluation)
        print(f"Saved feedback to DynamoDB")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'evaluation': evaluation,
                'message': 'Answer evaluated successfully'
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
