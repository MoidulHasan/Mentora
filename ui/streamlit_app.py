"""
Simple Streamlit UI for AI Tutoring Assistant Demo
Optional - for presentation purposes

To run: streamlit run ui/streamlit_app.py
"""
import streamlit as st
import requests
import json
from datetime import datetime

# API Base URL
API_BASE_URL = "http://localhost:8000/api/v1"


def create_student(name, email, difficulty):
    """Create a new student"""
    response = requests.post(
        f"{API_BASE_URL}/students",
        json={
            "name": name,
            "email": email,
            "preferred_difficulty": difficulty
        }
    )
    return response.json()


def start_session(student_id, topic, difficulty):
    """Start a tutoring session"""
    response = requests.post(
        f"{API_BASE_URL}/sessions",
        json={
            "student_id": student_id,
            "topic": topic,
            "difficulty_level": difficulty
        }
    )
    return response.json()


def send_message(session_id, message):
    """Send a message in the session"""
    response = requests.post(
        f"{API_BASE_URL}/sessions/{session_id}/message",
        json={
            "session_id": session_id,
            "message": message
        }
    )
    return response.json()


def get_progress(student_id):
    """Get student progress"""
    response = requests.get(f"{API_BASE_URL}/students/{student_id}/progress")
    return response.json()


def get_topics():
    """Get available topics"""
    response = requests.get(f"{API_BASE_URL}/topics")
    return response.json()


# Streamlit App
st.set_page_config(
    page_title="AI Tutoring Assistant",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Tutoring Assistant")
st.markdown("*Powered by LangChain & LangGraph*")

# Sidebar for student creation
with st.sidebar:
    st.header("Student Profile")

    if "student_id" not in st.session_state:
        st.subheader("Create Student Account")
        name = st.text_input("Name")
        email = st.text_input("Email")
        difficulty = st.selectbox(
            "Difficulty Level",
            ["beginner", "intermediate", "advanced"]
        )

        if st.button("Create Account"):
            if name and email:
                try:
                    student = create_student(name, email, difficulty)
                    st.session_state.student_id = student["id"]
                    st.session_state.student_name = student["name"]
                    st.success(f"Welcome, {name}!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            else:
                st.warning("Please fill in all fields")
    else:
        st.success(f"Logged in as: {st.session_state.student_name}")
        st.write(f"ID: {st.session_state.student_id[:8]}...")

        if st.button("View Progress"):
            progress = get_progress(st.session_state.student_id)
            st.subheader("Your Progress")
            st.metric("Sessions", progress["sessions_count"])
            st.metric("Avg Score", f"{progress['average_comprehension_score']:.2f}")
            st.write("**Topics Covered:**", ", ".join(progress["topics_covered"]))

        if st.button("Logout"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

# Main area
if "student_id" in st.session_state:
    # Session selection
    if "session_id" not in st.session_state:
        st.header("Start a Learning Session")

        col1, col2 = st.columns(2)

        with col1:
            try:
                topics = get_topics()
                topic_names = [t["name"] for t in topics]
                selected_topic = st.selectbox("Select Topic", topic_names)
            except:
                selected_topic = st.text_input("Enter Topic", "Python Basics")

        with col2:
            session_difficulty = st.selectbox(
                "Session Difficulty",
                ["beginner", "intermediate", "advanced"]
            )

        if st.button("Start Session", type="primary"):
            try:
                session = start_session(
                    st.session_state.student_id,
                    selected_topic,
                    session_difficulty
                )
                st.session_state.session_id = session["session_id"]
                st.session_state.topic = session["topic"]
                st.session_state.messages = [
                    {"role": "assistant", "content": session["explanation"]},
                    {"role": "assistant", "content": f"**Question:** {session['question']}"}
                ]
                st.rerun()
            except Exception as e:
                st.error(f"Error starting session: {str(e)}")

    else:
        # Active session
        st.header(f"Learning: {st.session_state.topic}")

        # Chat interface
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # User input
        if prompt := st.chat_input("Your answer..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.markdown(prompt)

            # Get tutor response
            try:
                response = send_message(st.session_state.session_id, prompt)

                # Add tutor feedback
                feedback_content = f"{response['feedback']}\n\n"
                feedback_content += f"*Comprehension Score: {response['comprehension_score']:.2f}*"

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": feedback_content
                })

                # Add follow-up question if exists
                if response.get("follow_up_question"):
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"**Next Question:** {response['follow_up_question']}"
                    })

                st.rerun()

            except Exception as e:
                st.error(f"Error: {str(e)}")

        # End session button
        if st.button("End Session"):
            del st.session_state.session_id
            del st.session_state.topic
            del st.session_state.messages
            st.rerun()

else:
    st.info("👈 Please create a student account in the sidebar to begin")

    # Show features
    st.header("Features")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("🎯 Interactive Learning")
        st.write("AI-powered explanations adapted to your level")

    with col2:
        st.subheader("❓ Smart Questions")
        st.write("Follow-up questions to test understanding")

    with col3:
        st.subheader("📊 Progress Tracking")
        st.write("Track your learning journey")
