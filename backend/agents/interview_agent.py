import uuid
import random
from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from db.models import Candidate, InterviewQA, PipelineStage


class InterviewState(TypedDict):
    candidate_id: str
    role_title: str
    experience_level: str
    resume_text: str
    questions: List[str]
    qa_history: List[dict]
    current_question_index: int
    total_score: Optional[float]
    is_complete: bool


QUESTIONS_BY_LEVEL = {
    "junior": [
        "What is the difference between a list and a tuple in Python?",
        "Explain what version control is and why it's important.",
        "What is the purpose of a REST API?",
        "Describe a small project you've built and the technologies you used.",
        "What does 'debugging' mean and how do you approach it?",
    ],
    "mid": [
        "Explain the difference between synchronous and asynchronous programming.",
        "What are design patterns? Name two you've used.",
        "How do you ensure code quality in a team environment?",
        "Describe a challenging bug you fixed and how you diagnosed it.",
        "What is the difference between SQL and NoSQL databases?",
    ],
    "senior": [
        "How would you design a scalable microservices architecture?",
        "Explain CAP theorem and its implications for distributed systems.",
        "How do you approach technical debt in a large codebase?",
        "Describe your experience leading or mentoring a development team.",
        "How do you handle performance bottlenecks in a production system?",
    ],
}


def _mock_evaluate(answer: str, time_taken: int) -> tuple[float, str]:
    """Score answer based on length and time taken."""
    if not answer.strip() or time_taken > 30:
        return 0.0, "No answer provided or time limit exceeded."

    words = len(answer.split())
    if words < 5:
        score = round(random.uniform(1, 3), 1)
        reasoning = "Answer too brief — needs more detail."
    elif words < 20:
        score = round(random.uniform(4, 6), 1)
        reasoning = "Partial answer — covers some aspects but lacks depth."
    elif words < 50:
        score = round(random.uniform(6, 8), 1)
        reasoning = "Good answer — covers the main points clearly."
    else:
        score = round(random.uniform(7.5, 10), 1)
        reasoning = "Detailed and comprehensive answer."

    return score, reasoning


class InterviewAgent:
    def __init__(self):
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(InterviewState)
        graph.add_node("generate_questions", self._generate_questions)
        graph.set_entry_point("generate_questions")
        graph.add_edge("generate_questions", END)
        return graph.compile()

    async def _generate_questions(self, state: InterviewState) -> InterviewState:
        level = state["experience_level"].lower()
        questions = QUESTIONS_BY_LEVEL.get(level, QUESTIONS_BY_LEVEL["mid"])
        return {**state, "questions": questions}

    async def _evaluate_answer(self, state: InterviewState) -> InterviewState:
        if not state["qa_history"]:
            return state
        latest = state["qa_history"][-1]
        score, reasoning = _mock_evaluate(
            latest.get("answer", ""), latest.get("time_taken_seconds", 30)
        )
        updated_qa = state["qa_history"][:-1] + [{**latest, "score": score, "reasoning": reasoning}]
        return {**state, "qa_history": updated_qa}

    async def _compute_final_score(self, state: InterviewState) -> InterviewState:
        scores = [qa.get("score", 0) for qa in state["qa_history"] if qa.get("score") is not None]
        total = (sum(scores) / (len(scores) * 10) * 100) if scores else 0.0
        return {**state, "total_score": total, "is_complete": True}

    async def generate_questions(self, db: AsyncSession, candidate_id: str) -> List[str]:
        result = await db.execute(
            select(Candidate).options(selectinload(Candidate.role)).where(Candidate.id == candidate_id)
        )
        candidate = result.scalar_one_or_none()
        if not candidate:
            raise ValueError(f"Candidate {candidate_id} not found")

        initial_state: InterviewState = {
            "candidate_id": candidate_id,
            "role_title": candidate.role.title,
            "experience_level": candidate.role.experience_level.value,
            "resume_text": candidate.resume_text or "",
            "questions": [],
            "qa_history": [],
            "current_question_index": 0,
            "total_score": None,
            "is_complete": False,
        }

        final_state = await self.graph.ainvoke(initial_state)
        return final_state["questions"]

    async def evaluate_answer(
        self, db: AsyncSession, candidate_id: str, question: str,
        answer: str, time_taken: int, question_index: int, qa_history: List[dict]
    ) -> dict:
        score, reasoning = _mock_evaluate(answer, time_taken)
        result_entry = {
            "question": question,
            "answer": answer,
            "time_taken_seconds": time_taken,
            "score": score,
            "reasoning": reasoning,
        }

        qa_record = InterviewQA(
            id=str(uuid.uuid4()),
            candidate_id=candidate_id,
            question=question,
            answer=answer,
            score=score,
            reasoning=reasoning,
            time_taken_seconds=time_taken,
            question_index=question_index,
        )
        db.add(qa_record)
        await db.commit()

        return result_entry

    async def finalize(self, db: AsyncSession, candidate_id: str, qa_history: List[dict]) -> float:
        scores = [qa.get("score", 0) for qa in qa_history if qa.get("score") is not None]
        total_score = (sum(scores) / (len(scores) * 10) * 100) if scores else 0.0

        result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
        candidate = result.scalar_one_or_none()
        if candidate:
            candidate.technical_score = total_score
            candidate.pipeline_stage = PipelineStage.HR_SCREENING
            await db.commit()

        return total_score


interview_agent = InterviewAgent()
