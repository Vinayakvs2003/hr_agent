import uuid
import random
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models import Candidate, PipelineStage
from services.rag_service import rag_service


class ATSState(TypedDict):
    candidate_id: str
    role_id: str
    resume_text: str
    jd_text: str
    ats_score: Optional[float]
    ats_reasoning: Optional[str]
    candidate_name: str
    candidate_email: str
    passed: Optional[bool]


def _mock_score(resume_text: str, jd_text: str) -> tuple[float, str]:
    """Score based on keyword overlap between resume and JD."""
    resume_lower = resume_text.lower()
    jd_lower = jd_text.lower()

    # Extract meaningful words from JD (length > 4)
    jd_words = set(w.strip(".,()[]") for w in jd_lower.split() if len(w) > 4)
    if not jd_words:
        score = round(random.uniform(60, 90), 1)
        return score, f"Mock ATS score: {score}/100 (no JD keywords to match)."

    matches = sum(1 for w in jd_words if w in resume_lower)
    match_ratio = matches / len(jd_words)

    # Scale to 40–95 range so results feel realistic
    score = round(40 + match_ratio * 55, 1)
    score = min(score, 95.0)

    matched_sample = [w for w in list(jd_words)[:20] if w in resume_lower][:5]
    reasoning = (
        f"Matched {matches}/{len(jd_words)} JD keywords. "
        f"Sample matches: {', '.join(matched_sample) or 'none'}. "
        f"Score: {score}/100."
    )
    return score, reasoning


class ATSAgent:
    def __init__(self):
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(ATSState)
        graph.add_node("fetch_jd", self._fetch_jd)
        graph.add_node("score_resume", self._score_resume)
        graph.add_node("decide_outcome", self._decide_outcome)

        graph.set_entry_point("fetch_jd")
        graph.add_edge("fetch_jd", "score_resume")
        graph.add_edge("score_resume", "decide_outcome")
        graph.add_edge("decide_outcome", END)

        return graph.compile()

    async def _fetch_jd(self, state: ATSState) -> ATSState:
        jd_text = await rag_service.query_jd(state["role_id"])
        return {**state, "jd_text": jd_text}

    async def _score_resume(self, state: ATSState) -> ATSState:
        score, reasoning = _mock_score(state["resume_text"], state["jd_text"])
        return {**state, "ats_score": score, "ats_reasoning": reasoning}

    async def _decide_outcome(self, state: ATSState) -> ATSState:
        passed = (state["ats_score"] or 0) >= 60
        return {**state, "passed": passed}

    async def run(self, db: AsyncSession, candidate_id: str, role_id: str, resume_text: str,
                  candidate_name: str, candidate_email: str) -> ATSState:
        initial_state: ATSState = {
            "candidate_id": candidate_id,
            "role_id": role_id,
            "resume_text": resume_text,
            "jd_text": "",
            "ats_score": None,
            "ats_reasoning": None,
            "candidate_name": candidate_name,
            "candidate_email": candidate_email,
            "passed": None,
        }

        final_state = await self.graph.ainvoke(initial_state)

        result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
        candidate = result.scalar_one_or_none()
        if candidate:
            candidate.ats_score = final_state["ats_score"]
            candidate.ats_reasoning = final_state["ats_reasoning"]
            candidate.pipeline_stage = (
                PipelineStage.ATS_PASSED if final_state["passed"] else PipelineStage.ATS_REJECTED
            )
            await db.commit()

        await rag_service.upsert_candidate(
            candidate_id,
            resume_text,
            {
                "name": candidate_name,
                "email": candidate_email,
                "role_id": role_id,
                "ats_score": str(final_state["ats_score"]),
                "stage": candidate.pipeline_stage.value if candidate else "unknown",
            },
        )

        return final_state


ats_agent = ATSAgent()
