# HR Recruitment Agent System

An end-to-end AI-powered HR recruitment pipeline built with Python, LangGraph, and FastAPI.

## Architecture

```
Candidate applies → ATS Agent (LangGraph) → Score ≥ 80%?
  ├── No  → Rejection Email (async)
  └── Yes → Technical Interview Agent (WebSocket + 30s timer)
              └── HR Screening Agent (contextual Q&A)
                    └── Scheduling Agent → Meeting Link + Confirmation Emails
                          └── HR Dashboard + Chatbot (WebSocket, RAG-grounded)
```

## Technology Choices & Justification

| Technology | Choice | Justification |
|---|---|---|
| Backend | Python + FastAPI | Mandatory; async-native, WebSocket support |
| Agent Framework | LangGraph | Mandatory; stateful graph execution |
| LLM | OpenAI GPT-4o | Best reasoning for ATS scoring, interview eval, HR chatbot |
| Database | PostgreSQL + SQLAlchemy (async) | Relational, great for pipeline queries; asyncpg for full async |
| Vector Store | ChromaDB | Lightweight, local, no infra needed; used for JD RAG and candidate search |
| Frontend | React + Vite + TypeScript | Fast, modern, excellent WebSocket support |
| Styling | Tailwind CSS | Rapid UI development |
| Email | Resend | Simple REST API, generous free tier, no SMTP config |
| Calendar/Meeting | Google Meet URL generation | No OAuth required for demo; generates valid meet.google.com links |

## System Modules

- **2.1 ATS Agent** — Parses resume, scores against JD via RAG (ChromaDB), 80% threshold
- **2.2 Technical Interview Agent** — 5 dynamic questions, 30s timer enforced frontend+backend, LLM scoring
- **2.3 HR Screening Agent** — Contextual questions derived from resume, avoids redundancy
- **2.4 Scheduling Agent** — Collects availability, generates meeting link, async dual email dispatch
- **2.5 HR Dashboard** — Candidate table, pipeline chart, role/stage filters
- **2.6 HR Chatbot** — WebSocket, RAG-grounded, can change stages and create roles

## Memory

- **Short-Term**: LangGraph state carries `resume_text`, `qa_history`, `conversation_history` across nodes within a session — no re-fetching
- **Long-Term**: Every agent writes to PostgreSQL before handoff; HR Chatbot reads exclusively from DB + ChromaDB

## Setup

### Prerequisites
- Python 3.11+
- PostgreSQL running locally
- Node.js 18+
- OpenAI API key
- Resend API key (optional for email)

### Backend

```bash
cd hr-agent/backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd hr-agent/frontend
npm install
npm run dev
```

### Database

Create a PostgreSQL database named `hr_agent`. Tables are auto-created on first startup via SQLAlchemy.

```sql
CREATE DATABASE hr_agent;
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | /api/roles/ | Create a job role |
| GET | /api/roles/ | List active roles |
| POST | /api/candidates/apply | Submit application + resume |
| GET | /api/candidates/{id} | Get candidate details |
| GET | /api/screening/{id}/questions | Get HR screening questions |
| POST | /api/screening/submit | Submit screening responses |
| POST | /api/candidates/availability | Submit availability + schedule |
| GET | /api/dashboard/overview | Pipeline overview stats |
| GET | /api/dashboard/candidates | Filtered candidate list |
| WS | /ws/interview/{candidateId} | Timed technical interview |
| WS | /ws/chat/{sessionId} | HR chatbot |

## Skill Coverage

All required skills from the course syllabus are implemented — see assignment mapping in the codebase.
