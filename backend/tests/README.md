# Backend Tests

This directory contains unit and integration tests for the backend API.

## Running Tests

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/test_auth_endpoints.py
```

### Run with Coverage
```bash
pytest --cov=. --cov-report=html
```

### Run with Verbose Output
```bash
pytest -v
```

## Test Structure

- `conftest.py`: Pytest configuration and fixtures
- `test_auth_endpoints.py`: Authentication endpoint tests
- `test_chat_endpoints.py`: Chat endpoint tests
- `test_job_application_endpoints.py`: Job application endpoint tests
- `test_integration_chat.py`: Integration tests for chat flow

## Test Fixtures

- `client`: FastAPI test client
- `db_session`: Database session for tests
- `test_user`: Test user fixture
- `auth_token`: Authentication token fixture
- `authenticated_client`: Authenticated test client

## Writing New Tests

1. Create a new test file: `test_<feature>.py`
2. Import necessary fixtures from `conftest.py`
3. Use `authenticated_client` for authenticated endpoints
4. Use `client` for public endpoints
5. Use `db_session` for database operations

Example:
```python
def test_my_endpoint(authenticated_client):
    response = authenticated_client.get("/api/my-endpoint")
    assert response.status_code == 200
```

