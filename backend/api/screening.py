from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.base import get_db
from db.models import Candidate, PipelineStage
from agents.screening_agent import screening_agent
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/screening", tags=["screening"])


class ScreeningSubmit(BaseModel):
    candidate_id: str
    responses: List[dict]  # [{"question": "...", "answer": "..."}]


@router.get("/{candidate_id}/questions")
async def get_screening_questions(candidate_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if candidate.pipeline_stage != PipelineStage.HR_SCREENING:
        raise HTTPException(status_code=400, detail="Candidate not in HR screening stage")

    questions = await screening_agent.generate_questions(db, candidate_id)
    return {"questions": questions}


@router.post("/submit")
async def submit_screening(payload: ScreeningSubmit, db: AsyncSession = Depends(get_db)):
    await screening_agent.save_responses(db, payload.candidate_id, payload.responses)
    return {"message": "Screening responses saved. Please submit your availability."}
