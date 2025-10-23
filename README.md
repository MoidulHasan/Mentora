# AI Tutoring Assistant

An intelligent tutoring system powered by **LangChain** and **LangGraph** that provides interactive, personalized learning experiences through conversational AI.

## Features

- **Interactive Tutoring**: AI-powered explanations adapted to student difficulty level
- **Follow-up Questions**: Automatic generation of questions to assess comprehension
- **Progress Tracking**: Track student learning journey across multiple sessions
- **Adaptive Learning**: Adjusts explanations based on student responses
- **Conversation State Management**: LangGraph-powered workflow for smooth conversation flow
- **REST API**: Comprehensive API with Swagger documentation

## Technology Stack

### Core Frameworks
- **LangChain**: LLM orchestration, prompt management, and chains
- **LangGraph**: Stateful conversation workflows
- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM

### LLM Provider
- **OpenAI GPT-3.5/GPT-4**: Primary language model

### Additional Tools
- **Pydantic**: Data validation
- **Uvicorn**: ASGI server
- **SQLite**: Database (easily replaceable with PostgreSQL)

## Project Structure

```
Mentora/
├── docs/
│   └── PRD.md                    # Product Requirements Document
├── src/
│   ├── api/
│   │   └── routes.py             # FastAPI route handlers
│   ├── chains/
│   │   ├── prompts.py            # LangChain prompt templates
│   │   └── tutor_chains.py       # LangChain chains
│   ├── core/
│   │   ├── config.py             # Configuration management
│   │   └── database.py           # Database setup
│   ├── graphs/
│   │   └── tutor_graph.py        # LangGraph workflow
│   ├── models/
│   │   ├── database.py           # SQLAlchemy models
│   │   └── schemas.py            # Pydantic schemas
│   ├── services/
│   │   └── tutor_service.py      # Business logic
│   ├── utils/
│   │   └── error_handlers.py     # Error handling utilities
│   └── main.py                   # FastAPI application entry point
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example                  # Environment variables template
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Installation

### Prerequisites
- Python 3.10 or higher
- OpenAI API key

### Setup Steps

1. **Clone the repository**
```bash
git clone <repository-url>
cd Mentora
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
```

Edit `.env` file and add your OpenAI API key:
```
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-3.5-turbo
DATABASE_URL=sqlite:///./tutoring.db
```

5. **Run the application**
```bash
python -m uvicorn src.main:app --reload
```

The application will start at `http://localhost:8000`

## API Documentation

Once the application is running, access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Usage Examples

### 1. Create a Student

```bash
curl -X POST "http://localhost:8000/api/v1/students" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "preferred_difficulty": "beginner"
  }'
```

Response:
```json
{
  "id": "uuid-here",
  "name": "John Doe",
  "email": "john@example.com",
  "preferred_difficulty": "beginner",
  "created_at": "2025-10-24T...",
  "updated_at": "2025-10-24T..."
}
```

### 2. Start a Tutoring Session

```bash
curl -X POST "http://localhost:8000/api/v1/sessions" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "uuid-from-step-1",
    "topic": "Python Basics",
    "difficulty_level": "beginner"
  }'
```

Response:
```json
{
  "session_id": "session-uuid",
  "topic": "Python Basics",
  "difficulty_level": "beginner",
  "explanation": "Python is a high-level programming language...",
  "question": "Can you explain what makes Python different from other languages?",
  "started_at": "2025-10-24T..."
}
```

### 3. Send a Message (Answer Question)

```bash
curl -X POST "http://localhost:8000/api/v1/sessions/{session_id}/message" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-uuid",
    "message": "Python is easier to read and has simpler syntax"
  }'
```

Response:
```json
{
  "session_id": "session-uuid",
  "feedback": "Great answer! You've identified key features...",
  "comprehension_score": 0.85,
  "needs_clarification": false,
  "follow_up_question": "What are some common use cases for Python?",
  "timestamp": "2025-10-24T..."
}
```

### 4. Check Student Progress

```bash
curl -X GET "http://localhost:8000/api/v1/students/{student_id}/progress"
```

Response:
```json
{
  "student_id": "uuid",
  "topics_covered": ["Python Basics", "Data Structures"],
  "sessions_count": 5,
  "total_time_minutes": 75,
  "average_comprehension_score": 0.82,
  "strengths": ["Python Basics", "Web Development"],
  "areas_for_improvement": ["Calculus"],
  "last_session_date": "2025-10-24T..."
}
```

## How It Works

### LangGraph Workflow

The application uses LangGraph to manage conversation flow:

```
[START] → [Explain Topic] → [Ask Question] → [Wait for Response]
                                                      ↓
                                            [Evaluate Response]
                                                      ↓
                                    [Good Understanding] ← ? → [Needs Clarification]
                                            ↓                           ↓
                                      [Complete]                [Provide Clarification]
                                                                        ↓
                                                                [Ask New Question]
```

### LangChain Chains

Five specialized chains power different aspects of tutoring:

1. **Explanation Chain**: Generates topic explanations
2. **Question Chain**: Creates follow-up questions
3. **Evaluation Chain**: Assesses student comprehension
4. **Clarification Chain**: Provides simplified re-explanations
5. **Topic Selection Chain**: Suggests appropriate topics

## Corner Cases Handled

The application handles various edge cases:

### Input Validation
- Empty/null messages → Returns error with helpful message
- Oversized input → Truncated to 1000 characters
- Invalid session ID → Returns 404 error
- Malformed JSON → Returns 400 with validation errors

### LLM-related Issues
- **Rate Limits**: Exponential backoff retry (3 attempts)
- **Timeouts**: 30s timeout with retry logic
- **Invalid API Key**: Fails with clear configuration error
- **Token Limits**: Context window management

### State Management
- Session recovery from database if state is lost
- Conversation history truncation to prevent memory overflow
- Graceful handling of concurrent requests

### Error Responses
All errors return structured responses:
```json
{
  "error": "Error type",
  "detail": "Detailed error message",
  "timestamp": "2025-10-24T..."
}
```

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ --cov=src --cov-report=html
```

## Demo Preparation

### Quick Demo Script

1. **Start the server**
```bash
python -m uvicorn src.main:app --reload
```

2. **Open Swagger UI**: http://localhost:8000/docs

3. **Demo Flow**:
   - Create a student (POST /students)
   - Start session (POST /sessions)
   - Send message (POST /sessions/{id}/message)
   - Check progress (GET /students/{id}/progress)

### Sample Topics Available
- Python Basics
- Data Structures
- Calculus
- Machine Learning
- Web Development

## Challenges Faced & Solutions

### 1. Context Management
**Challenge**: Maintaining conversation context across multiple API calls

**Solution**:
- Used LangGraph for stateful workflow management
- Stored conversation history in database
- Reconstructed state from recent messages when needed

### 2. Response Quality
**Challenge**: Ensuring consistent, high-quality tutoring responses

**Solution**:
- Carefully crafted prompt templates with clear instructions
- Used structured output format for evaluation
- Implemented validation and fallback mechanisms

### 3. LLM Rate Limits
**Challenge**: OpenAI API rate limits during testing

**Solution**:
- Implemented exponential backoff retry logic
- Added request queuing
- Used appropriate tier API keys

### 4. State Machine Complexity
**Challenge**: Managing complex conversation flows

**Solution**:
- Used LangGraph's visual flow design
- Modular node functions
- Comprehensive testing of state transitions

## Future Enhancements

- Multi-modal support (images, diagrams)
- Voice-based interaction
- Quiz generation
- Advanced analytics dashboard
- Mobile application
- Integration with LMS platforms

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License.

## Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with LangChain & LangGraph**

*Project created for educational purposes*
