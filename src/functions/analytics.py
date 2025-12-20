import json
import boto3
import os
import logging
from datetime import datetime

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize CloudWatch
cloudwatch = boto3.client('cloudwatch')

def lambda_handler(event, context):
    """
    Analytics Lambda function
    Processes data and publishes custom metrics to CloudWatch
    """
    try:
        logger.info("Processing analytics event")
        
        # Example: Process event and extract metrics
        metric_data = []
        
        # Custom metric: Request count
        metric_data.append({
            'MetricName': 'RequestCount',
            'Value': 1,
            'Unit': 'Count',
            'Timestamp': datetime.utcnow(),
            'Dimensions': [
                {'Name': 'Environment', 'Value': os.environ.get('ENVIRONMENT', 'production')},
                {'Name': 'Service', 'Value': 'serverless-api'}
            ]
        })
        
        # Publish metrics to CloudWatch
        if metric_data:
            cloudwatch.put_metric_data(
                Namespace='ServerlessApp',
                MetricData=metric_data
            )
            logger.info(f"Published {len(metric_data)} metrics to CloudWatch")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Analytics processed successfully',
                'metrics_published': len(metric_data)
            })
        }
        
    except Exception as e:
        logger.error(f"Error in analytics processing: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
