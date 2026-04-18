import json
import uuid
from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models import Candidate, Role, PipelineStage, ExperienceLevel
from services.rag_service import rag_service


class ChatState(TypedDict):
    session_id: str
    user_message: str
    conversation_history: List[dict]
    db_context: Optional[str]
    response: Optional[str]
    action_taken: Optional[str]


class HRChatbotAgent:
    """Mock HR chatbot — answers from DB context, no LLM needed."""

    def __init__(self):
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(ChatState)
        graph.add_node("classify_intent", self._classify_intent)
        graph.add_node("fetch_db_context", self._fetch_db_context)
        graph.add_node("generate_response", self._generate_response)

        graph.set_entry_point("classify_intent")
        graph.add_edge("classify_intent", "fetch_db_context")
        graph.add_edge("fetch_db_context", "generate_response")
        graph.add_edge("generate_response", END)

        return graph.compile()

    async def _classify_intent(self, state: ChatState) -> ChatState:
        return state

    async def _fetch_db_context(self, state: ChatState) -> ChatState:
        return state

    async def _generate_response(self, state: ChatState) -> ChatState:
        msg = state["user_message"].lower()
        ctx = state.get("db_context") or ""

        # Route to canned responses based on keywords
        if any(w in msg for w in ["how many", "count", "total", "number of"]):
            response = ctx or "I don't have enough data yet. Try adding some candidates first."
        elif any(w in msg for w in ["stage", "pipeline", "status"]):
            response = ctx or "No pipeline data available yet."
        elif any(w in msg for w in ["role", "position", "job"]):
            response = ctx or "No active roles found. Create one from the dashboard."
        elif any(w in msg for w in ["hire", "hired", "offer"]):
            response = "To mark a candidate as hired, update their pipeline stage to 'hired' from the dashboard."
        elif any(w in msg for w in ["reject", "rejected"]):
            response = "Rejected candidates are those who didn't meet the ATS threshold or were manually rejected."
        elif any(w in msg for w in ["score", "ats", "screening"]):
            response = ctx or "ATS scores are calculated based on keyword matching between the resume and job description."
        elif any(w in msg for w in ["hello", "hi", "hey"]):
            response = "Hi! I'm your HR assistant. Ask me about candidates, pipeline stages, or roles."
        elif any(w in msg for w in ["help", "what can you"]):
            response = (
                "I can help you with:\n"
                "• Pipeline summary (e.g. 'how many candidates passed ATS?')\n"
                "• Candidate stages and scores\n"
                "• Active roles info\n"
                "• General recruitment questions"
            )
        else:
            response = f"Here's the current recruitment summary:\n\n{ctx}" if ctx else (
                "I'm in mock mode — I can answer questions about your pipeline data. "
                "Try asking 'how many candidates are there?' or 'what roles are active?'"
            )

        return {**state, "response": response}

    async def run(self, db: AsyncSession, session_id: str, user_message: str,
                  conversation_history: List[dict]) -> dict:
        db_context = await self._build_db_context(db, user_message)

        initial_state: ChatState = {
            "session_id": session_id,
            "user_message": user_message,
            "conversation_history": conversation_history,
            "db_context": db_context,
            "response": None,
            "action_taken": None,
        }

        final_state = await self.graph.ainvoke(initial_state)
        return {"response": final_state["response"] or "Sorry, I couldn't process that.", "action": None}

    async def _build_db_context(self, db: AsyncSession, query: str) -> str:
        context_parts = []

        result = await db.execute(select(Candidate))
        candidates = result.scalars().all()

        stage_counts: dict = {}
        for c in candidates:
            stage = c.pipeline_stage.value
            stage_counts[stage] = stage_counts.get(stage, 0) + 1

        context_parts.append(f"Total candidates: {len(candidates)}")
        if stage_counts:
            context_parts.append("Pipeline breakdown:")
            for stage, count in stage_counts.items():
                context_parts.append(f"  • {stage.replace('_', ' ').title()}: {count}")

        roles_result = await db.execute(select(Role).where(Role.is_active == True))
        roles = roles_result.scalars().all()
        if roles:
            context_parts.append(f"Active roles ({len(roles)}): {', '.join(r.title for r in roles)}")
        else:
            context_parts.append("No active roles.")

        return "\n".join(context_parts)

    async def _execute_action(self, db: AsyncSession, action: dict) -> dict:
        action_type = action.get("action")

        if action_type == "stage_change":
            candidate_id = action.get("candidate_id")
            new_stage = action.get("new_stage")
            try:
                result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
                candidate = result.scalar_one_or_none()
                if candidate:
                    candidate.pipeline_stage = PipelineStage(new_stage)
                    await db.commit()
                    return {"message": f"Stage updated to {new_stage} for {candidate.name}."}
            except Exception as e:
                return {"message": f"Failed to update stage: {e}"}

        elif action_type == "create_role":
            try:
                role = Role(
                    id=str(uuid.uuid4()),
                    title=action.get("title"),
                    description=action.get("description"),
                    experience_level=ExperienceLevel(action.get("experience_level", "mid")),
                    headcount_target=action.get("headcount_target", 1),
                    required_skills=action.get("required_skills", []),
                )
                db.add(role)
                await db.commit()
                await rag_service.upsert_jd(role.id, role.description)
                return {"message": f"Role '{role.title}' created successfully."}
            except Exception as e:
                return {"message": f"Failed to create role: {e}"}

        return {"message": "Action executed."}


chatbot_agent = HRChatbotAgent()
