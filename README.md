# BolHisab 2.0 — AIRA
### Your Intelligent Business Co-Pilot

BolHisab 2.0 is a voice-first, agentic business assistant designed for small retailers and Kirana shop owners.

AIRA helps shopkeepers manage customer credit, sales and inventory through natural voice interactions.

## Key Features
- Gemini Live voice interaction
- Telugu, English and mixed-language interaction
- Customer lookup and outstanding balance retrieval
- Product and inventory lookup
- Credit sale previews
- Explicit transaction approval
- Backend validation and database verification
- Stock update previews and approval

## Technology Stack
- Google Gemini Live API
- Google Agent Development Kit (ADK)
- Python
- FastAPI
- SQLAlchemy
- SQLite

## Project Structure
- `aira_agent/` — AIRA agent and tool orchestration
- `backend/` — API, business logic, database models and tools
- `docs/` — Project documentation
- `frontend/` — Frontend workspace

## Setup

1. Clone this repository.
2. Install dependencies:

   `pip install -r requirements.txt`

3. Create `aira_agent/.env` and add:

   `GOOGLE_API_KEY=your_gemini_api_key`

4. Start the backend:

   `py -m uvicorn backend.app.main:app --reload --port 8001`

5. In another terminal, start ADK:

   `py -c "import sys; from google.adk.cli import main; sys.argv=['adk','web','--port','8000']; main()"`

6. Open `http://localhost:8000/dev-ui/`

7. Backend API documentation: `http://127.0.0.1:8001/docs`

## Development Status

The prototype includes a working Gemini Live voice agent, customer and product lookup, inventory retrieval, transaction previews, approval-based sales and database verification.

Additional interface, deployment and advanced capabilities are under development.

## Security
API keys, local databases, ADK session files and environment files are excluded from this repository. Never commit secrets.

---
**Team:** AI Alchemists  
**Project:** BolHisab 2.0 — AIRA  
**Problem Statement:** Voice-Driven Agentic Workflow Automation
