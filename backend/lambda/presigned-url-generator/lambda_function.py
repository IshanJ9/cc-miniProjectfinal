import json
import boto3
import os
import base64

s3_client = boto3.client('s3')

def lambda_handler(event, context):
    """Accept file upload directly and store in S3"""
    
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
        # Handle both API Gateway and Lambda Function URL formats
        if isinstance(event.get('body'), str):
            body = json.loads(event.get('body', '{}'))
        else:
            body = event.get('body', event)  # Function URL sends body directly
        
        print(f"Received request - userId: {body.get('userId')}, fileName: {body.get('fileName')}")
        
        user_id = body.get('userId')
        file_name = body.get('fileName')
        file_content_base64 = body.get('fileContent')
        content_type = body.get('contentType', 'application/pdf')
        bucket = os.environ.get('RESUME_BUCKET')
        
        # Validate required fields
        if not user_id or not file_name or not file_content_base64 or not bucket:
            missing = []
            if not user_id: missing.append('userId')
            if not file_name: missing.append('fileName')
            if not file_content_base64: missing.append('fileContent')
            if not bucket: missing.append('RESUME_BUCKET environment variable')
            
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({
                    'error': f'Missing required parameters: {", ".join(missing)}'
                })
            }
        
        # Decode base64 file content
        try:
            file_bytes = base64.b64decode(file_content_base64)
            print(f"Decoded file size: {len(file_bytes)} bytes")
        except Exception as decode_error:
            print(f"Error decoding base64: {str(decode_error)}")
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'error': 'Invalid base64 file content'})
            }
        
        # Upload to S3
        s3_key = file_name
        print(f"Uploading to s3://{bucket}/{s3_key}")
        
        s3_client.put_object(
            Bucket=bucket,
            Key=s3_key,
            Body=file_bytes,
            ContentType=content_type,
            Metadata={
                'user-id': user_id,
                'original-filename': file_name.split('/')[-1]
            }
        )
        
        print(f"Successfully uploaded to S3: {s3_key}")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'message': 'File uploaded successfully',
                'fileKey': s3_key,
                's3Url': f's3://{bucket}/{s3_key}'
            })
        }
    
    except Exception as e:
        print(f"Error uploading file: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }
