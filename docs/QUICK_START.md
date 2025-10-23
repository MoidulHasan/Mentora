# Quick Start Guide - AI Tutoring Assistant

## For 5-Minute Presentation Demo

### Pre-Demo Setup (5 minutes before)

1. **Install Dependencies**
```bash
cd Mentora
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure Environment**
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. **Seed Demo Data**
```bash
python scripts/seed_data.py
```

4. **Start the Server**
```bash
python -m uvicorn src.main:app --reload
```

Server will run at: http://localhost:8000

---

## Demo Flow (5 Minutes)

### Minute 1: Introduction (30 seconds)
**Say:**
"I've built an AI Tutoring Assistant using LangChain and LangGraph. It provides interactive tutoring, asks follow-up questions, and tracks student progress."

**Show:**
- Project structure on screen
- Briefly mention tech stack

---

### Minute 2-3: Live Demo via Swagger (2 minutes)

**Open:** http://localhost:8000/docs

#### Step 1: Create a Student (20 seconds)
```json
POST /api/v1/students
{
  "name": "Demo Student",
  "email": "demo@example.com",
  "preferred_difficulty": "beginner"
}
```
**Copy the `id` from response**

#### Step 2: Start Tutoring Session (30 seconds)
```json
POST /api/v1/sessions
{
  "student_id": "paste-id-here",
  "topic": "Python Basics",
  "difficulty_level": "beginner"
}
```

**Show:**
- The AI's explanation
- The follow-up question
**Copy the `session_id`**

#### Step 3: Answer the Question (30 seconds)
```json
POST /api/v1/sessions/{session_id}/message
{
  "message": "Python is easy to read and has simple syntax compared to other languages"
}
```

**Show:**
- Feedback from AI
- Comprehension score
- Next follow-up question

#### Step 4: Check Progress (20 seconds)
```json
GET /api/v1/students/{student_id}/progress
```

**Show:**
- Topics covered
- Average comprehension score
- Session statistics

---

### Minute 4: Technical Deep-Dive (1 minute)

**Show Code Snippets:**

1. **LangGraph Workflow** (src/graphs/tutor_graph.py)
```
Explain → Ask Question → Evaluate Response →
  ↓
[Good] → Complete
  OR
[Needs Clarification] → Provide Clarification → Ask Again
```

2. **LangChain Prompts** (src/chains/prompts.py)
Show the explanation template

3. **Key Features:**
- State management with LangGraph
- LangChain chains for different tasks
- FastAPI for REST endpoints
- SQLite for persistence

---

### Minute 5: Challenges & Q&A (1 minute)

**Challenges Faced:**

1. **Context Management**
   - Problem: Maintaining conversation context across API calls
   - Solution: LangGraph state machine + database persistence

2. **Response Quality**
   - Problem: Ensuring consistent tutoring quality
   - Solution: Well-crafted prompts with structured output

3. **Rate Limits**
   - Problem: OpenAI API rate limits
   - Solution: Exponential backoff retry logic

**Corner Cases Handled:**
- Input validation (empty messages, oversized input)
- LLM errors (timeouts, rate limits, auth errors)
- Session state recovery
- Graceful error responses

**Tools Used:**
- LangChain - LLM orchestration
- LangGraph - Conversation flow
- FastAPI - REST API
- OpenAI GPT - Language model
- SQLAlchemy - Database ORM

---

## Backup Plan

If live demo fails, show:
1. Pre-recorded video/screenshots
2. Code walkthrough
3. Architecture diagram

---

## Quick Commands Reference

```bash
# Start server
python -m uvicorn src.main:app --reload

# Seed data
python scripts/seed_data.py

# Run tests
pytest tests/ -v

# View Swagger
http://localhost:8000/docs

# Optional: Run Streamlit UI
streamlit run ui/streamlit_app.py
```

---

## Sample Demo Data

**Student IDs** (from seed script):
- Alice Johnson (beginner)
- Bob Smith (intermediate)
- Charlie Brown (advanced)

**Available Topics:**
- Python Basics
- Data Structures
- Calculus
- Machine Learning
- Web Development
- Database Design
- Linear Algebra
- Object-Oriented Programming

---

## Evaluation Criteria Checklist

- [x] **Features implemented**
  - Interactive tutoring with explanations
  - Follow-up question generation
  - Progress tracking
  - Adaptive responses

- [x] **Tools and libraries**
  - LangChain ✓
  - LangGraph ✓
  - FastAPI ✓
  - OpenAI API ✓

- [x] **Live demo**
  - Swagger UI ready ✓
  - Sample data seeded ✓

- [x] **Corner case handling**
  - Input validation ✓
  - Error handling ✓
  - Rate limits ✓
  - Timeouts ✓

- [x] **Challenges documented**
  - See PRD.md and README.md

- [x] **GitHub repository**
  - All code committed
  - README with instructions
  - Documentation included

---

## Tips for Smooth Demo

1. **Test everything 10 minutes before**
2. **Have Swagger UI open in one tab**
3. **Have student_id and session_id ready to copy**
4. **Close unnecessary browser tabs**
5. **Have backup screenshots ready**
6. **Practice the flow at least once**

---

## Common Issues & Solutions

**Issue:** "Module not found"
**Solution:** Ensure virtual environment is activated

**Issue:** "OpenAI API error"
**Solution:** Check .env file has correct API key

**Issue:** "Database locked"
**Solution:** Restart the server

**Issue:** "Port 8000 already in use"
**Solution:** `lsof -ti:8000 | xargs kill` or use different port

---

Good luck with your presentation! 🎓
