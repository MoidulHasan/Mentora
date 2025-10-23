"""
Unit tests for database models
"""
import pytest
from src.models.database import Student, TutoringSession, Message, Topic, DifficultyLevel, MessageType


def test_student_creation(db_session):
    """Test creating a student"""
    student = Student(
        id="test-123",
        name="John Doe",
        email="john@example.com",
        preferred_difficulty=DifficultyLevel.BEGINNER
    )

    db_session.add(student)
    db_session.commit()

    retrieved = db_session.query(Student).filter(Student.id == "test-123").first()
    assert retrieved is not None
    assert retrieved.name == "John Doe"
    assert retrieved.email == "john@example.com"
    assert retrieved.preferred_difficulty == DifficultyLevel.BEGINNER


def test_session_creation(db_session):
    """Test creating a tutoring session"""
    # Create student first
    student = Student(
        id="student-1",
        name="Jane Doe",
        email="jane@example.com"
    )
    db_session.add(student)
    db_session.commit()

    # Create session
    session = TutoringSession(
        id="session-1",
        student_id="student-1",
        topic="Python Basics",
        difficulty_level=DifficultyLevel.BEGINNER
    )
    db_session.add(session)
    db_session.commit()

    retrieved = db_session.query(TutoringSession).filter(
        TutoringSession.id == "session-1"
    ).first()

    assert retrieved is not None
    assert retrieved.topic == "Python Basics"
    assert retrieved.student_id == "student-1"
    assert retrieved.is_active == 1


def test_message_creation(db_session):
    """Test creating a message"""
    # Create student and session first
    student = Student(id="student-1", name="Test", email="test@test.com")
    db_session.add(student)

    session = TutoringSession(
        id="session-1",
        student_id="student-1",
        topic="Test Topic",
        difficulty_level=DifficultyLevel.BEGINNER
    )
    db_session.add(session)
    db_session.commit()

    # Create message
    message = Message(
        session_id="session-1",
        message_type=MessageType.STUDENT_QUESTION,
        content="What is Python?"
    )
    db_session.add(message)
    db_session.commit()

    retrieved = db_session.query(Message).filter(
        Message.session_id == "session-1"
    ).first()

    assert retrieved is not None
    assert retrieved.content == "What is Python?"
    assert retrieved.message_type == MessageType.STUDENT_QUESTION


def test_topic_creation(db_session):
    """Test creating a topic"""
    topic = Topic(
        name="Python Basics",
        description="Introduction to Python",
        category="Programming"
    )
    db_session.add(topic)
    db_session.commit()

    retrieved = db_session.query(Topic).filter(Topic.name == "Python Basics").first()
    assert retrieved is not None
    assert retrieved.description == "Introduction to Python"
    assert retrieved.category == "Programming"


def test_student_session_relationship(db_session):
    """Test relationship between student and sessions"""
    student = Student(id="student-1", name="Test", email="test@test.com")
    db_session.add(student)
    db_session.commit()

    # Add multiple sessions
    session1 = TutoringSession(
        id="session-1",
        student_id="student-1",
        topic="Topic 1",
        difficulty_level=DifficultyLevel.BEGINNER
    )
    session2 = TutoringSession(
        id="session-2",
        student_id="student-1",
        topic="Topic 2",
        difficulty_level=DifficultyLevel.INTERMEDIATE
    )
    db_session.add_all([session1, session2])
    db_session.commit()

    retrieved_student = db_session.query(Student).filter(Student.id == "student-1").first()
    assert len(retrieved_student.sessions) == 2
    assert retrieved_student.sessions[0].topic in ["Topic 1", "Topic 2"]
