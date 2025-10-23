"""
FastAPI routes for the AI Tutoring Assistant
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from src.core.database import get_db
from src.models.schemas import (
    StudentCreate, StudentResponse, StudentUpdate,
    SessionCreate, SessionResponse,
    MessageCreate, TutorResponse,
    ProgressResponse, SessionHistoryResponse,
    TopicCreate, TopicResponse,
    ErrorResponse
)
from src.services.tutor_service import TutorService
from datetime import datetime

router = APIRouter()


# Student Endpoints
@router.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
async def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    """Create a new student"""
    try:
        # Check if email already exists
        existing = TutorService.get_student_by_email(db, student.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Student with email {student.email} already exists"
            )

        new_student = TutorService.create_student(db, student)
        return new_student
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/students/{student_id}", response_model=StudentResponse)
async def get_student(student_id: str, db: Session = Depends(get_db)):
    """Get student by ID"""
    student = TutorService.get_student(db, student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student {student_id} not found"
        )
    return student


# Session Endpoints
@router.post("/sessions", status_code=status.HTTP_201_CREATED)
async def create_session(session: SessionCreate, db: Session = Depends(get_db)):
    """Start a new tutoring session"""
    try:
        result = await TutorService.create_session(db, session)
        return {
            "session_id": result["session"].id,
            "topic": result["session"].topic,
            "difficulty_level": result["session"].difficulty_level,
            "explanation": result["explanation"],
            "question": result["question"],
            "started_at": result["session"].started_at
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating session: {str(e)}"
        )


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str, db: Session = Depends(get_db)):
    """Get session details"""
    session = TutorService.get_session(db, session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )

    return SessionResponse(
        id=session.id,
        student_id=session.student_id,
        topic=session.topic,
        difficulty_level=session.difficulty_level,
        started_at=session.started_at,
        ended_at=session.ended_at,
        is_active=bool(session.is_active),
        comprehension_score=session.comprehension_score,
        questions_asked=session.questions_asked,
        questions_answered=session.questions_answered
    )


@router.post("/sessions/{session_id}/message")
async def send_message(session_id: str, message: MessageCreate, db: Session = Depends(get_db)):
    """Send a message in a tutoring session"""
    try:
        # Override session_id from path
        message.session_id = session_id

        result = await TutorService.send_message(db, message)
        return {
            "session_id": session_id,
            "feedback": result["feedback"],
            "comprehension_score": result["comprehension_score"],
            "needs_clarification": result["needs_clarification"],
            "follow_up_question": result.get("follow_up_question"),
            "timestamp": datetime.utcnow()
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing message: {str(e)}"
        )


@router.delete("/sessions/{session_id}", response_model=SessionResponse)
async def end_session(session_id: str, db: Session = Depends(get_db)):
    """End a tutoring session"""
    try:
        session = TutorService.end_session(db, session_id)
        return SessionResponse(
            id=session.id,
            student_id=session.student_id,
            topic=session.topic,
            difficulty_level=session.difficulty_level,
            started_at=session.started_at,
            ended_at=session.ended_at,
            is_active=bool(session.is_active),
            comprehension_score=session.comprehension_score,
            questions_asked=session.questions_asked,
            questions_answered=session.questions_answered
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# Progress Endpoints
@router.get("/students/{student_id}/progress", response_model=ProgressResponse)
async def get_student_progress(student_id: str, db: Session = Depends(get_db)):
    """Get student's learning progress"""
    # Verify student exists
    student = TutorService.get_student(db, student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student {student_id} not found"
        )

    progress = TutorService.get_student_progress(db, student_id)
    return progress


@router.get("/students/{student_id}/history")
async def get_student_history(student_id: str, db: Session = Depends(get_db)):
    """Get student's session history"""
    from src.models.database import TutoringSession

    student = TutorService.get_student(db, student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student {student_id} not found"
        )

    sessions = db.query(TutoringSession).filter(
        TutoringSession.student_id == student_id
    ).order_by(TutoringSession.started_at.desc()).all()

    return {
        "student_id": student_id,
        "total_sessions": len(sessions),
        "sessions": [
            SessionResponse(
                id=s.id,
                student_id=s.student_id,
                topic=s.topic,
                difficulty_level=s.difficulty_level,
                started_at=s.started_at,
                ended_at=s.ended_at,
                is_active=bool(s.is_active),
                comprehension_score=s.comprehension_score,
                questions_asked=s.questions_asked,
                questions_answered=s.questions_answered
            ) for s in sessions
        ]
    }


# Topic Endpoints
@router.get("/topics", response_model=List[TopicResponse])
async def get_topics(db: Session = Depends(get_db)):
    """Get all available topics"""
    topics = TutorService.get_all_topics(db)
    return topics


@router.post("/topics", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
async def create_topic(topic: TopicCreate, db: Session = Depends(get_db)):
    """Create a new topic (admin endpoint)"""
    try:
        new_topic = TutorService.create_topic(
            db,
            name=topic.name,
            description=topic.description,
            category=topic.category
        )
        return new_topic
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error creating topic: {str(e)}"
        )


# Health Check
@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "service": "AI Tutoring Assistant"
    }
