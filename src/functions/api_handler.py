import json
import boto3
import os
import logging
from datetime import datetime
from decimal import Decimal
from boto3.dynamodb.conditions import Key

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS services
dynamodb = boto3.resource('dynamodb')
table_name = os.environ.get('TABLE_NAME', 'ServerlessAppData')
table = dynamodb.Table(table_name)

class DecimalEncoder(json.JSONEncoder):
    """Helper class to convert DynamoDB Decimal types to JSON"""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def create_response(status_code, body):
    """Create API Gateway response"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
        },
        'body': json.dumps(body, cls=DecimalEncoder)
    }

def lambda_handler(event, context):
    """
    Main Lambda handler for API operations
    Supports CRUD operations on DynamoDB
    """
    try:
        logger.info(f"Received event: {json.dumps(event)}")
        
        http_method = event.get('httpMethod', '')
        path = event.get('path', '')
        
        # Route to appropriate handler
        if path == '/health':
            return handle_health_check()
        elif path == '/items':
            if http_method == 'GET':
                return handle_get_items(event)
            elif http_method == 'POST':
                return handle_create_item(event)
        elif path.startswith('/items/'):
            item_id = path.split('/')[-1]
            if http_method == 'GET':
                return handle_get_item(item_id)
            elif http_method == 'PUT':
                return handle_update_item(item_id, event)
            elif http_method == 'DELETE':
                return handle_delete_item(item_id)
        
        return create_response(404, {'error': 'Not Found', 'path': path})
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return create_response(500, {'error': 'Internal Server Error', 'message': str(e)})

def handle_health_check():
    """Health check endpoint"""
    return create_response(200, {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'serverless-api'
    })

def handle_get_items(event):
    """Get all items with pagination"""
    try:
        # Parse query parameters
        query_params = event.get('queryStringParameters') or {}
        limit = int(query_params.get('limit', 50))
        
        # Scan with limit
        response = table.scan(Limit=limit)
        items = response.get('Items', [])
        
        logger.info(f"Retrieved {len(items)} items")
        
        return create_response(200, {
            'items': items,
            'count': len(items),
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error getting items: {str(e)}")
        return create_response(500, {'error': str(e)})

def handle_get_item(item_id):
    """Get single item by ID"""
    try:
        response = table.get_item(Key={'id': item_id})
        
        if 'Item' not in response:
            return create_response(404, {'error': 'Item not found', 'id': item_id})
        
        return create_response(200, response['Item'])
        
    except Exception as e:
        logger.error(f"Error getting item: {str(e)}")
        return create_response(500, {'error': str(e)})

def handle_create_item(event):
    """Create new item"""
    try:
        body = json.loads(event.get('body', '{}'))
        
        if not body:
            return create_response(400, {'error': 'Request body is required'})
        
        # Generate unique ID
        import uuid
        item_id = str(uuid.uuid4())
        
        # Create item
        item = {
            'id': item_id,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            **body
        }
        
        table.put_item(Item=item)
        logger.info(f"Created item: {item_id}")
        
        return create_response(201, item)
        
    except json.JSONDecodeError:
        return create_response(400, {'error': 'Invalid JSON in request body'})
    except Exception as e:
        logger.error(f"Error creating item: {str(e)}")
        return create_response(500, {'error': str(e)})

def handle_update_item(item_id, event):
    """Update existing item"""
    try:
        body = json.loads(event.get('body', '{}'))
        
        if not body:
            return create_response(400, {'error': 'Request body is required'})
        
        # Check if item exists
        response = table.get_item(Key={'id': item_id})
        if 'Item' not in response:
            return create_response(404, {'error': 'Item not found', 'id': item_id})
        
        # Build update expression
        update_expr = "SET updated_at = :updated_at"
        expr_values = {':updated_at': datetime.utcnow().isoformat()}
        
        for key, value in body.items():
            if key != 'id':  # Don't update the primary key
                update_expr += f", {key} = :{key}"
                expr_values[f":{key}"] = value
        
        # Update item
        response = table.update_item(
            Key={'id': item_id},
            UpdateExpression=update_expr,
            ExpressionAttributeValues=expr_values,
            ReturnValues='ALL_NEW'
        )
        
        logger.info(f"Updated item: {item_id}")
        return create_response(200, response['Attributes'])
        
    except json.JSONDecodeError:
        return create_response(400, {'error': 'Invalid JSON in request body'})
    except Exception as e:
        logger.error(f"Error updating item: {str(e)}")
        return create_response(500, {'error': str(e)})

def handle_delete_item(item_id):
    """Delete item"""
    try:
        # Check if item exists
        response = table.get_item(Key={'id': item_id})
        if 'Item' not in response:
            return create_response(404, {'error': 'Item not found', 'id': item_id})
        
        # Delete item
        table.delete_item(Key={'id': item_id})
        logger.info(f"Deleted item: {item_id}")
        
        return create_response(200, {
            'message': 'Item deleted successfully',
            'id': item_id
        })
        
    except Exception as e:
        logger.error(f"Error deleting item: {str(e)}")
        return create_response(500, {'error': str(e)})
