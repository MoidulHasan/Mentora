"""
Database models for the AI Tutoring Assistant
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class DifficultyLevel(str, enum.Enum):
    """Difficulty levels for tutoring sessions"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class MessageType(str, enum.Enum):
    """Types of messages in a conversation"""
    STUDENT_QUESTION = "student_question"
    TUTOR_EXPLANATION = "tutor_explanation"
    TUTOR_QUESTION = "tutor_question"
    STUDENT_ANSWER = "student_answer"
    TUTOR_FEEDBACK = "tutor_feedback"
    CLARIFICATION = "clarification"


class Student(Base):
    """Student model for storing student information"""
    __tablename__ = "students"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    preferred_difficulty = Column(SQLEnum(DifficultyLevel), default=DifficultyLevel.BEGINNER)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    sessions = relationship("TutoringSession", back_populates="student", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Student(id={self.id}, name={self.name})>"


class TutoringSession(Base):
    """Tutoring session model for tracking individual learning sessions"""
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, index=True)
    student_id = Column(String, ForeignKey("students.id"), nullable=False)
    topic = Column(String, nullable=False)
    difficulty_level = Column(SQLEnum(DifficultyLevel), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    is_active = Column(Integer, default=1)  # 1 for active, 0 for ended

    # Progress metrics
    comprehension_score = Column(Float, default=0.0)
    questions_asked = Column(Integer, default=0)
    questions_answered = Column(Integer, default=0)

    # Relationships
    student = relationship("Student", back_populates="sessions")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<TutoringSession(id={self.id}, topic={self.topic}, student={self.student_id})>"


class Message(Base):
    """Message model for storing conversation history"""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    message_type = Column(SQLEnum(MessageType), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Optional metadata
    confidence_score = Column(Float, nullable=True)
    evaluation_result = Column(String, nullable=True)  # JSON string for evaluation details

    # Relationships
    session = relationship("TutoringSession", back_populates="messages")

    def __repr__(self):
        return f"<Message(id={self.id}, type={self.message_type}, session={self.session_id})>"


class Topic(Base):
    """Topic model for storing available tutoring topics"""
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=True)  # e.g., "Mathematics", "Programming", "Science"
    difficulty_level = Column(SQLEnum(DifficultyLevel), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Topic(id={self.id}, name={self.name}, category={self.category})>"
