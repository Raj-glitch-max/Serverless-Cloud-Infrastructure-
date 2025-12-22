import json
import pytest
from unittest.mock import MagicMock, patch
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'functions'))

from api_handler import lambda_handler, create_response

@pytest.fixture
def mock_table():
    with patch('api_handler.table') as mock:
        yield mock

def test_health_check():
    """Test health check endpoint"""
    event = {
        'httpMethod': 'GET',
        'path': '/health'
    }
    
    response = lambda_handler(event, None)
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert body['status'] == 'healthy'

def test_get_items(mock_table):
    """Test get all items"""
    mock_table.scan.return_value = {
        'Items': [
            {'id': '1', 'name': 'Test Item 1'},
            {'id': '2', 'name': 'Test Item 2'}
        ]
    }
    
    event = {
        'httpMethod': 'GET',
        'path': '/items',
        'queryStringParameters': {'limit': '50'}
    }
    
    response = lambda_handler(event, None)
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert len(body['items']) == 2

def test_create_item(mock_table):
    """Test create item"""
    event = {
        'httpMethod': 'POST',
        'path': '/items',
        'body': json.dumps({'name': 'New Item', 'description': 'Test'})
    }
    
    response = lambda_handler(event, None)
    
    assert response['statusCode'] == 201
    body = json.loads(response['body'])
    assert 'id' in body
    assert body['name'] == 'New Item'

def test_get_item_not_found(mock_table):
    """Test get non-existent item"""
    mock_table.get_item.return_value = {}
    
    event = {
        'httpMethod': 'GET',
        'path': '/items/999'
    }
    
    response = lambda_handler(event, None)
    
    assert response['statusCode'] == 404

def test_create_response():
    """Test response helper"""
    response = create_response(200, {'message': 'success'})
    
    assert response['statusCode'] == 200
    assert 'Access-Control-Allow-Origin' in response['headers']
    body = json.loads(response['body'])
    assert body['message'] == 'success'
