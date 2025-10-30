import json
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb')

def create_or_update_user(user_id: str, email: str = None):
    """Create or update user in Users table without name attributes"""
    try:
        users_table = dynamodb.Table('InterviewBuddy-Users')
        
        item = {
            'userId': user_id,
            'email': email or 'unknown@example.com',
            'createdAt': datetime.utcnow().isoformat(),
            'lastLogin': datetime.utcnow().isoformat(),
            'ttl': int(datetime.utcnow().timestamp()) + (90 * 24 * 60 * 60)
        }
        
        users_table.put_item(Item=item)
        return True
    except Exception as e:
        print(f"Error creating user: {str(e)}")
        return False

def lambda_handler(event, context):
    """Lambda for post-authentication trigger"""
    try:
        user_id = event['request']['userAttributes']['sub']
        email = event['request']['userAttributes'].get('email', '')
        
        # Create/update user in DynamoDB
        create_or_update_user(user_id, email)
        
        return event
    except Exception as e:
        print(f"Error in lambda_handler: {str(e)}")
        return event
