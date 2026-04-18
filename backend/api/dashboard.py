from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.base import get_db
from db.models import Candidate, Role, InterviewQA, PipelineStage
from schemas.candidate import CandidateOut, StageUpdate

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview")
async def dashboard_overview(db: AsyncSession = Depends(get_db)):
    candidates_result = await db.execute(select(Candidate))
    candidates = candidates_result.scalars().all()

    roles_result = await db.execute(select(Role).where(Role.is_active == True))
    roles = roles_result.scalars().all()

    stage_counts = {}
    for c in candidates:
        stage = c.pipeline_stage.value
        stage_counts[stage] = stage_counts.get(stage, 0) + 1

    return {
        "total_candidates": len(candidates),
        "total_roles": len(roles),
        "stage_counts": stage_counts,
        "roles": [{"id": r.id, "title": r.title, "headcount_target": r.headcount_target} for r in roles],
    }


@router.get("/candidates", response_model=list[CandidateOut])
async def get_all_candidates(
    role_id: str = None,
    stage: str = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Candidate)
    if role_id:
        query = query.where(Candidate.role_id == role_id)
    if stage:
        try:
            query = query.where(Candidate.pipeline_stage == PipelineStage(stage))
        except ValueError:
            pass
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/candidates/{candidate_id}/interview-qa")
async def get_interview_qa(candidate_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(InterviewQA)
        .where(InterviewQA.candidate_id == candidate_id)
        .order_by(InterviewQA.question_index)
    )
    qa_list = result.scalars().all()
    return [
        {
            "question": qa.question,
            "answer": qa.answer,
            "score": qa.score,
            "reasoning": qa.reasoning,
            "time_taken_seconds": qa.time_taken_seconds,
        }
        for qa in qa_list
    ]


@router.patch("/candidates/stage")
async def update_stage(payload: StageUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == payload.candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Candidate not found")
    candidate.pipeline_stage = payload.stage
    await db.commit()
    return {"message": f"Stage updated to {payload.stage.value}"}
