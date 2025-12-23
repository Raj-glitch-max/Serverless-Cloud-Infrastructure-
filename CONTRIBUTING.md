# Contributing to Serverless Cloud Infrastructure

Thank you for your interest in contributing! Please follow these guidelines.

## Getting Started

1. Fork the repository
2. Clone: `git clone https://github.com/YOUR_USERNAME/serverless-cloud-infrastructure.git`
3. Create branch: `git checkout -b feature/your-feature`
4. Make changes and test
5. Commit and push
6. Create Pull Request

## Development Setup

### Prerequisites
- Python 3.11+
- AWS CLI configured
- AWS SAM CLI installed
- Docker (for local testing)

### Local Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r tests/requirements-test.txt

# Run tests
pytest tests/ -v

# Local API testing
sam local start-api
curl http://localhost:3000/health
```

## Code Standards

### Python
- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings to functions
- Maximum line length: 100 characters
- Use meaningful variable names

### Lambda Functions
- Keep functions focused and small
- Handle errors gracefully
- Log important events
- Use environment variables for config
- Return proper HTTP status codes

### SAM Templates
- Use clear resource names
- Add descriptions to parameters
- Tag all resources
- Follow AWS best practices
- Document custom configurations

## Testing

All code must be tested:

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html

# Specific test
pytest tests/test_api_handler.py -v

# Integration tests (requires AWS)
sam build
sam local invoke ApiFunction --event events/test-event.json
```

## Pull Request Guidelines

1. Ensure tests pass locally
2. Update documentation
3. Add tests for new features
4. Follow commit message format
5. Keep changes focused
6. Update CHANGELOG.md

## Commit Message Format

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `refactor`: Code refactoring
- `chore`: Maintenance

Examples:
- `feat(lambda): add new API endpoint for analytics`
- `fix(dynamodb): handle missing item gracefully`
- `docs(readme): update deployment instructions`

## AWS Resources

When modifying AWS resources:
- Test in development environment first
- Estimate cost impact
- Update IAM policies if needed
- Document any new permissions
- Consider backwards compatibility

## Security

- Never commit credentials
- Use IAM roles, not access keys
- Follow principle of least privilege
- Scan for vulnerabilities
- Report security issues privately

## Questions?

Open an issue with the `question` label for any questions.

Thank you for contributing!
