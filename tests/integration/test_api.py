"""
Integration tests for API endpoints
"""
import pytest
from fastapi import status


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_create_student(client, sample_student_data):
    """Test creating a new student"""
    response = client.post("/api/v1/students", json=sample_student_data)
    assert response.status_code == status.HTTP_201_CREATED

    data = response.json()
    assert data["name"] == sample_student_data["name"]
    assert data["email"] == sample_student_data["email"]
    assert "id" in data
    assert "created_at" in data


def test_create_duplicate_student(client, sample_student_data):
    """Test creating a student with duplicate email"""
    # Create first student
    response1 = client.post("/api/v1/students", json=sample_student_data)
    assert response1.status_code == status.HTTP_201_CREATED

    # Try to create duplicate
    response2 = client.post("/api/v1/students", json=sample_student_data)
    assert response2.status_code == status.HTTP_400_BAD_REQUEST


def test_get_student(client, sample_student_data):
    """Test retrieving a student"""
    # Create student
    create_response = client.post("/api/v1/students", json=sample_student_data)
    student_id = create_response.json()["id"]

    # Get student
    response = client.get(f"/api/v1/students/{student_id}")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["id"] == student_id
    assert data["name"] == sample_student_data["name"]


def test_get_nonexistent_student(client):
    """Test getting a student that doesn't exist"""
    response = client.get("/api/v1/students/nonexistent-id")
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_topics(client):
    """Test getting all topics"""
    response = client.get("/api/v1/topics")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_create_topic(client):
    """Test creating a new topic"""
    topic_data = {
        "name": "Test Topic",
        "description": "A test topic",
        "category": "Testing"
    }

    response = client.post("/api/v1/topics", json=topic_data)
    assert response.status_code == status.HTTP_201_CREATED

    data = response.json()
    assert data["name"] == topic_data["name"]
    assert data["description"] == topic_data["description"]


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_invalid_endpoint(client):
    """Test accessing invalid endpoint"""
    response = client.get("/api/v1/invalid")
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_input_validation_empty_student_name(client):
    """Test input validation for empty student name"""
    invalid_data = {
        "name": "",
        "email": "test@example.com"
    }

    response = client.post("/api/v1/students", json=invalid_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_input_validation_invalid_email(client):
    """Test input validation for invalid email"""
    invalid_data = {
        "name": "Test Student",
        "email": "not-an-email"
    }

    response = client.post("/api/v1/students", json=invalid_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
