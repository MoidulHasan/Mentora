"""
Pydantic schemas for API request/response validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from src.models.database import DifficultyLevel, MessageType


# Student Schemas
class StudentCreate(BaseModel):
    """Schema for creating a new student"""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    preferred_difficulty: Optional[DifficultyLevel] = DifficultyLevel.BEGINNER


class StudentUpdate(BaseModel):
    """Schema for updating student information"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    preferred_difficulty: Optional[DifficultyLevel] = None


class StudentResponse(BaseModel):
    """Schema for student response"""
    id: str
    name: str
    email: str
    preferred_difficulty: DifficultyLevel
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Session Schemas
class SessionCreate(BaseModel):
    """Schema for creating a new tutoring session"""
    student_id: str
    topic: str = Field(..., min_length=1, max_length=200)
    difficulty_level: DifficultyLevel = DifficultyLevel.BEGINNER


class SessionResponse(BaseModel):
    """Schema for session response"""
    id: str
    student_id: str
    topic: str
    difficulty_level: DifficultyLevel
    started_at: datetime
    ended_at: Optional[datetime]
    is_active: bool
    comprehension_score: float
    questions_asked: int
    questions_answered: int

    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    """Schema for sending a message in a session"""
    session_id: str
    message: str = Field(..., min_length=1, max_length=1000)


class MessageResponse(BaseModel):
    """Schema for message response"""
    id: int
    session_id: str
    message_type: MessageType
    content: str
    timestamp: datetime
    confidence_score: Optional[float]

    class Config:
        from_attributes = True


class TutorResponse(BaseModel):
    """Schema for tutor's response to student"""
    session_id: str
    message: str
    message_type: MessageType
    follow_up_question: Optional[str] = None
    confidence_score: Optional[float] = None
    timestamp: datetime


# Progress Schemas
class ProgressResponse(BaseModel):
    """Schema for student progress response"""
    student_id: str
    topics_covered: List[str]
    sessions_count: int
    total_time_minutes: int
    average_comprehension_score: float
    strengths: List[str]
    areas_for_improvement: List[str]
    last_session_date: Optional[datetime]


class SessionHistoryResponse(BaseModel):
    """Schema for session history"""
    sessions: List[SessionResponse]
    total_sessions: int


# Topic Schemas
class TopicCreate(BaseModel):
    """Schema for creating a new topic"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = None
    difficulty_level: Optional[DifficultyLevel] = None


class TopicResponse(BaseModel):
    """Schema for topic response"""
    id: int
    name: str
    description: Optional[str]
    category: Optional[str]
    difficulty_level: Optional[DifficultyLevel]
    created_at: datetime

    class Config:
        from_attributes = True


# Error Response
class ErrorResponse(BaseModel):
    """Schema for error responses"""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
