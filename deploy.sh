#!/bin/bash

# Deployment script for serverless infrastructure

set -e

ENVIRONMENT=${1:-production}
REGION=${2:-us-east-1}
STACK_NAME="${ENVIRONMENT}-serverless-infrastructure"

echo "================================================"
echo "Deploying Serverless Infrastructure"
echo "Environment: $ENVIRONMENT"
echo "Region: $REGION"
echo "Stack: $STACK_NAME"
echo "================================================"

# Build and package
echo "Building Lambda functions..."
sam build

# Deploy
echo "Deploying to AWS..."
sam deploy \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides Environment="$ENVIRONMENT" \
  --confirm-changeset \
  --resolve-s3

# Get outputs
echo ""
echo "Deployment complete! Outputs:"
aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query 'Stacks[0].Outputs' \
  --output table

echo ""
echo "✅ Deployment successful!"
