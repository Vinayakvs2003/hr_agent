import uuid
from typing import TypedDict, Optional, List
from datetime import datetime
from langgraph.graph import StateGraph, END
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models import Candidate, PipelineStage
from services.email_service import EmailService
from config import settings


def _generate_meet_link() -> str:
    """Generate a Google Meet-style link."""
    code = uuid.uuid4().hex[:10]
    return f"https://meet.google.com/{code[:3]}-{code[3:7]}-{code[7:]}"


class SchedulingState(TypedDict):
    candidate_id: str
    availability_slots: List[str]
    selected_slot: Optional[str]
    meeting_link: Optional[str]
    emails_sent: bool
    error: Optional[str]


class SchedulingAgent:
    """LangGraph agent for interview scheduling and email dispatch."""

    def __init__(self):
        self.email_service = EmailService()
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(SchedulingState)
        graph.add_node("select_slot", self._select_slot)
        graph.add_node("generate_meeting", self._generate_meeting)
        graph.add_node("send_emails", self._send_emails)

        graph.set_entry_point("select_slot")
        graph.add_edge("select_slot", "generate_meeting")
        graph.add_edge("generate_meeting", "send_emails")
        graph.add_edge("send_emails", END)

        return graph.compile()

    async def _select_slot(self, state: SchedulingState) -> SchedulingState:
        slots = state["availability_slots"]
        selected = slots[0] if slots else datetime.utcnow().isoformat()
        return {**state, "selected_slot": selected}

    async def _generate_meeting(self, state: SchedulingState) -> SchedulingState:
        link = _generate_meet_link()
        return {**state, "meeting_link": link}

    async def _send_emails(self, state: SchedulingState) -> SchedulingState:
        # Email sending is done in run() with db access
        return {**state, "emails_sent": False}

    async def run(self, db: AsyncSession, candidate_id: str, availability_slots: List[str]) -> SchedulingState:
        initial_state: SchedulingState = {
            "candidate_id": candidate_id,
            "availability_slots": availability_slots,
            "selected_slot": None,
            "meeting_link": None,
            "emails_sent": False,
            "error": None,
        }

        final_state = await self.graph.ainvoke(initial_state)

        # Persist and send emails with DB access
        result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
        candidate = result.scalar_one_or_none()

        if candidate:
            candidate.meeting_link = final_state["meeting_link"]
            candidate.availability = availability_slots
            try:
                candidate.interview_scheduled_at = datetime.fromisoformat(
                    final_state["selected_slot"].replace("Z", "+00:00")
                )
            except Exception:
                candidate.interview_scheduled_at = datetime.utcnow()

            candidate.pipeline_stage = PipelineStage.INTERVIEW_SCHEDULED
            await db.commit()
            await db.refresh(candidate)

            # Async email dispatch
            success = await self.email_service.send_interview_confirmation(
                db,
                candidate,
                final_state["meeting_link"],
                final_state["selected_slot"],
            )
            final_state["emails_sent"] = success

        return final_state


scheduling_agent = SchedulingAgent()
