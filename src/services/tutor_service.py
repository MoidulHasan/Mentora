"""
Service layer for tutoring operations
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from src.models.database import Student, TutoringSession, Message, Topic, MessageType, DifficultyLevel
from src.models.schemas import StudentCreate, SessionCreate, MessageCreate
from src.graphs.tutor_graph import tutor_workflow


class TutorService:
    """Service for managing tutoring operations"""

    @staticmethod
    def create_student(db: Session, student_data: StudentCreate) -> Student:
        """Create a new student"""
        student = Student(
            id=str(uuid.uuid4()),
            name=student_data.name,
            email=student_data.email,
            preferred_difficulty=student_data.preferred_difficulty or DifficultyLevel.BEGINNER
        )
        db.add(student)
        db.commit()
        db.refresh(student)
        return student

    @staticmethod
    def get_student(db: Session, student_id: str) -> Optional[Student]:
        """Get student by ID"""
        return db.query(Student).filter(Student.id == student_id).first()

    @staticmethod
    def get_student_by_email(db: Session, email: str) -> Optional[Student]:
        """Get student by email"""
        return db.query(Student).filter(Student.email == email).first()

    @staticmethod
    async def create_session(db: Session, session_data: SessionCreate) -> dict:
        """Create a new tutoring session and start the workflow"""
        # Verify student exists
        student = TutorService.get_student(db, session_data.student_id)
        if not student:
            raise ValueError(f"Student {session_data.student_id} not found")

        # Get previous topics
        previous_sessions = db.query(TutoringSession).filter(
            TutoringSession.student_id == session_data.student_id,
            TutoringSession.is_active == 0
        ).all()
        previous_topics = [s.topic for s in previous_sessions]

        # Create session
        session = TutoringSession(
            id=str(uuid.uuid4()),
            student_id=session_data.student_id,
            topic=session_data.topic,
            difficulty_level=session_data.difficulty_level,
            is_active=1
        )
        db.add(session)
        db.commit()
        db.refresh(session)

        # Start the tutoring workflow
        workflow_result = await tutor_workflow.start_explanation(
            session_id=session.id,
            student_id=session_data.student_id,
            topic=session_data.topic,
            difficulty_level=session_data.difficulty_level.value,
            previous_topics=previous_topics
        )

        # Save explanation message
        explanation_msg = Message(
            session_id=session.id,
            message_type=MessageType.TUTOR_EXPLANATION,
            content=workflow_result["tutor_message"]
        )
        db.add(explanation_msg)

        # Save question message
        question_msg = Message(
            session_id=session.id,
            message_type=MessageType.TUTOR_QUESTION,
            content=workflow_result["current_question"]
        )
        db.add(question_msg)

        session.questions_asked += 1
        db.commit()

        return {
            "session": session,
            "explanation": workflow_result["tutor_message"],
            "question": workflow_result["current_question"],
            "workflow_state": workflow_result
        }

    @staticmethod
    async def send_message(db: Session, message_data: MessageCreate) -> dict:
        """Process student message and get tutor response"""
        # Get session
        session = db.query(TutoringSession).filter(
            TutoringSession.id == message_data.session_id
        ).first()

        if not session:
            raise ValueError(f"Session {message_data.session_id} not found")

        if not session.is_active:
            raise ValueError(f"Session {message_data.session_id} is not active")

        # Save student message
        student_msg = Message(
            session_id=session.id,
            message_type=MessageType.STUDENT_ANSWER,
            content=message_data.message
        )
        db.add(student_msg)
        session.questions_answered += 1

        # Get conversation history to reconstruct state
        messages = db.query(Message).filter(
            Message.session_id == session.id
        ).order_by(Message.timestamp.desc()).limit(10).all()

        # Find the last explanation and question
        last_explanation = None
        last_question = None
        for msg in reversed(messages):
            if msg.message_type == MessageType.TUTOR_EXPLANATION and not last_explanation:
                last_explanation = msg.content
            if msg.message_type == MessageType.TUTOR_QUESTION and not last_question:
                last_question = msg.content

        # Create state for workflow
        from src.graphs.tutor_graph import TutorState
        state = TutorState(
            session_id=session.id,
            student_id=session.student_id,
            topic=session.topic,
            difficulty_level=session.difficulty_level.value,
            previous_topics=[],
            current_explanation=last_explanation,
            current_question=last_question,
            student_response=message_data.message,
            comprehension_score=0.0,
            needs_clarification=False,
            feedback="",
            tutor_message="",
            message_type="",
            next_action=""
        )

        # Process the response through workflow
        result = await tutor_workflow.process_student_response(state, message_data.message)

        # Update session comprehension score (running average)
        current_avg = session.comprehension_score
        total_answered = session.questions_answered
        new_avg = ((current_avg * (total_answered - 1)) + result["comprehension_score"]) / total_answered
        session.comprehension_score = round(new_avg, 2)

        # Save tutor's feedback
        feedback_msg = Message(
            session_id=session.id,
            message_type=MessageType(result["message_type"]),
            content=result["tutor_message"],
            confidence_score=result["comprehension_score"]
        )
        db.add(feedback_msg)

        # If there's a follow-up question, save it
        follow_up_question = result.get("current_question")
        if follow_up_question:
            question_msg = Message(
                session_id=session.id,
                message_type=MessageType.TUTOR_QUESTION,
                content=follow_up_question
            )
            db.add(question_msg)
            session.questions_asked += 1

        db.commit()

        return {
            "feedback": result["tutor_message"],
            "comprehension_score": result["comprehension_score"],
            "needs_clarification": result["needs_clarification"],
            "follow_up_question": follow_up_question
        }

    @staticmethod
    def end_session(db: Session, session_id: str) -> TutoringSession:
        """End a tutoring session"""
        session = db.query(TutoringSession).filter(
            TutoringSession.id == session_id
        ).first()

        if not session:
            raise ValueError(f"Session {session_id} not found")

        session.is_active = 0
        session.ended_at = datetime.utcnow()
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_session(db: Session, session_id: str) -> Optional[TutoringSession]:
        """Get session by ID"""
        return db.query(TutoringSession).filter(TutoringSession.id == session_id).first()

    @staticmethod
    def get_student_progress(db: Session, student_id: str) -> dict:
        """Get student's learning progress"""
        sessions = db.query(TutoringSession).filter(
            TutoringSession.student_id == student_id
        ).all()

        if not sessions:
            return {
                "student_id": student_id,
                "topics_covered": [],
                "sessions_count": 0,
                "total_time_minutes": 0,
                "average_comprehension_score": 0.0,
                "strengths": [],
                "areas_for_improvement": [],
                "last_session_date": None
            }

        # Calculate metrics
        topics_covered = list(set([s.topic for s in sessions]))
        total_sessions = len(sessions)
        avg_score = sum([s.comprehension_score for s in sessions]) / total_sessions

        # Calculate total time (estimate 5 min per question asked)
        total_questions = sum([s.questions_asked for s in sessions])
        total_time = total_questions * 5

        # Identify strengths and weaknesses
        topic_scores = {}
        for session in sessions:
            if session.topic not in topic_scores:
                topic_scores[session.topic] = []
            topic_scores[session.topic].append(session.comprehension_score)

        topic_averages = {topic: sum(scores) / len(scores) for topic, scores in topic_scores.items()}
        sorted_topics = sorted(topic_averages.items(), key=lambda x: x[1], reverse=True)

        strengths = [topic for topic, score in sorted_topics[:3] if score >= 0.7]
        areas_for_improvement = [topic for topic, score in sorted_topics if score < 0.6]

        last_session = max(sessions, key=lambda s: s.started_at)

        return {
            "student_id": student_id,
            "topics_covered": topics_covered,
            "sessions_count": total_sessions,
            "total_time_minutes": total_time,
            "average_comprehension_score": round(avg_score, 2),
            "strengths": strengths,
            "areas_for_improvement": areas_for_improvement,
            "last_session_date": last_session.started_at
        }

    @staticmethod
    def create_topic(db: Session, name: str, description: str = None, category: str = None) -> Topic:
        """Create a new topic"""
        topic = Topic(name=name, description=description, category=category)
        db.add(topic)
        db.commit()
        db.refresh(topic)
        return topic

    @staticmethod
    def get_all_topics(db: Session) -> List[Topic]:
        """Get all available topics"""
        return db.query(Topic).all()
