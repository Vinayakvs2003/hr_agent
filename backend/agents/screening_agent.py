from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from db.models import Candidate, PipelineStage


class ScreeningState(TypedDict):
    candidate_id: str
    resume_text: str
    role_title: str
    experience_level: str
    questions: List[str]
    responses: List[dict]
    is_complete: bool


QUESTIONS_BY_LEVEL = {
    "junior": [
        "What is your expected joining date?",
        "Are you currently pursuing or have you recently completed your studies?",
        "What are your salary expectations for this role?",
        "Are you open to working on-site, hybrid, or remotely?",
        "Do you have any internship or project experience relevant to this role?",
    ],
    "mid": [
        "What is your current notice period?",
        "When would you be available to join?",
        "What are your salary expectations?",
        "Are you open to relocation if required?",
        "Do you prefer remote, hybrid, or on-site work?",
    ],
    "senior": [
        "What is your current notice period?",
        "What are your salary expectations for a senior role?",
        "Are you open to leading a team or mentoring junior developers?",
        "Do you have any competing offers or interviews in progress?",
        "What is your preferred work arrangement — remote, hybrid, or on-site?",
    ],
}


class ScreeningAgent:
    def __init__(self):
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(ScreeningState)
        graph.add_node("generate_questions", self._generate_questions)
        graph.set_entry_point("generate_questions")
        graph.add_edge("generate_questions", END)
        return graph.compile()

    async def _generate_questions(self, state: ScreeningState) -> ScreeningState:
        level = state["experience_level"].lower()
        questions = QUESTIONS_BY_LEVEL.get(level, QUESTIONS_BY_LEVEL["mid"])
        return {**state, "questions": questions}

    async def generate_questions(self, db: AsyncSession, candidate_id: str) -> List[str]:
        result = await db.execute(
            select(Candidate).options(selectinload(Candidate.role)).where(Candidate.id == candidate_id)
        )
        candidate = result.scalar_one_or_none()
        if not candidate:
            raise ValueError(f"Candidate {candidate_id} not found")

        initial_state: ScreeningState = {
            "candidate_id": candidate_id,
            "resume_text": candidate.resume_text or "",
            "role_title": candidate.role.title,
            "experience_level": candidate.role.experience_level.value,
            "questions": [],
            "responses": [],
            "is_complete": False,
        }

        final_state = await self.graph.ainvoke(initial_state)
        return final_state["questions"]

    async def save_responses(self, db: AsyncSession, candidate_id: str, responses: List[dict]) -> None:
        result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
        candidate = result.scalar_one_or_none()
        if candidate:
            candidate.hr_screening_data = responses
            candidate.pipeline_stage = PipelineStage.INTERVIEW_SCHEDULED
            await db.commit()


screening_agent = ScreeningAgent()
