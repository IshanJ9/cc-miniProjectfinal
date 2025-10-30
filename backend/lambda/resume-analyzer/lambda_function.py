import json
import boto3
import os
from typing import Dict, Any
from datetime import datetime
import uuid
from decimal import Decimal

# Initialize AWS services
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
interviews_table = dynamodb.Table('InterviewBuddy-Interviews')
users_table = dynamodb.Table('InterviewBuddy-Users')

def extract_resume_text(bucket: str, key: str) -> str:
    """Extract text content from resume file"""
    try:
        response = s3_client.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read()
        
        # For now, assume text format (PDF/DOCX parsing would need additional libraries)
        if key.endswith('.txt'):
            return content.decode('utf-8')
        else:
            # For binary formats, return a placeholder message
            return f"[Resume file: {key}] - Please ensure resume is in text format for full analysis"
    except Exception as e:
        print(f"Error reading resume: {str(e)}")
        raise

def analyze_resume_with_gemini(resume_text: str) -> Dict[str, Any]:
    """Mock resume analysis - returns demo data instantly"""
    # Return mock analysis data (no Gemini API needed)
    # Use Decimal for DynamoDB compatibility
    return {
        "strengths": [
            "Strong technical skills demonstrated",
            "Clear communication and documentation",
            "Relevant industry experience",
            "Problem-solving capabilities evident",
            "Team collaboration experience"
        ],
        "weaknesses": [
            "Limited leadership experience mentioned",
            "Could add more quantifiable achievements",
            "Missing specific project outcomes",
            "Needs more industry certifications"
        ],
        "keywords": [
            "Python", "JavaScript", "AWS", "React", "Node.js",
            "Docker", "API Development", "Database Design",
            "Agile", "Git", "CI/CD", "Cloud Computing"
        ],
        "suggested_improvements": [
            "Add specific metrics and KPIs for each project (e.g., '30% performance improvement')",
            "Include leadership roles and team management experience",
            "Add industry certifications (AWS, Azure, etc.)",
            "Expand on technical problem-solving examples",
            "Include links to portfolio or GitHub projects"
        ],
        "job_matches": [
            "Software Engineer",
            "Full Stack Developer",
            "Cloud Engineer",
            "Backend Developer",
            "DevOps Engineer"
        ],
        "overall_score": 8,  # Use integer instead of float for DynamoDB
        "summary": "Strong technical background with demonstrated proficiency in modern development stack. The resume shows good project experience and technical capabilities across multiple programming languages and frameworks. To strengthen the profile, consider adding more quantifiable achievements, leadership examples, and industry certifications. Overall, well-positioned for software engineering and cloud engineering roles."
    }

def save_analysis_to_dynamodb(user_id: str, analysis: Dict[str, Any], resume_key: str) -> str:
    """Save resume analysis to DynamoDB"""
    try:
        import uuid
        from datetime import datetime
        
        analysis_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        # Save to Interviews table with analysis data
        interviews_table.put_item(
            Item={
                'interviewId': analysis_id,
                'userId': user_id,
                'type': 'resume_analysis',
                'resumeKey': resume_key,
                'analysis': analysis,
                'timestamp': timestamp,
                'ttl': int(datetime.utcnow().timestamp()) + (90 * 24 * 60 * 60)  # 90 days
            }
        )
        
        return analysis_id
    except Exception as e:
        print(f"Error saving analysis: {str(e)}")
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
        resume_key = body.get('resumeKey')
        bucket = os.environ.get('RESUME_BUCKET', 'interview-buddy-resumes-516723929570')
        
        print(f"Analyzing resume: userId={user_id}, resumeKey={resume_key}, bucket={bucket}")
        
        if not user_id or not resume_key:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'error': 'Missing required parameters: userId or resumeKey'})
            }
        
        # Extract resume text
        resume_text = extract_resume_text(bucket, resume_key)
        print(f"Extracted resume text, length: {len(resume_text)}")
        
        # Analyze with mock data
        analysis = analyze_resume_with_gemini(resume_text)
        print(f"Analysis complete, score: {analysis['overall_score']}")
        
        # Save to DynamoDB
        analysis_id = save_analysis_to_dynamodb(user_id, analysis, resume_key)
        print(f"Saved to DynamoDB with ID: {analysis_id}")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'analysisId': analysis_id,
                'analysis': analysis,
                'message': 'Resume analyzed successfully'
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
