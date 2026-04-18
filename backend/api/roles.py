import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from db.base import get_db
from db.models import Role, Candidate, PipelineStage
from schemas.candidate import RoleCreate, RoleOut
from services.rag_service import rag_service

router = APIRouter(prefix="/roles", tags=["roles"])


@router.post("/", response_model=RoleOut)
async def create_role(payload: RoleCreate, db: AsyncSession = Depends(get_db)):
    role = Role(
        id=str(uuid.uuid4()),
        **payload.model_dump(),
    )
    db.add(role)
    await db.commit()
    await db.refresh(role)
    # Index JD in vector store for RAG
    await rag_service.upsert_jd(role.id, role.description)
    return role


@router.get("/", response_model=list[RoleOut])
async def list_roles(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role).where(Role.is_active == True))
    return result.scalars().all()


@router.get("/{role_id}", response_model=RoleOut)
async def get_role(role_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@router.get("/{role_id}/summary")
async def role_summary(role_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    candidates_result = await db.execute(
        select(Candidate).where(Candidate.role_id == role_id)
    )
    candidates = candidates_result.scalars().all()

    stage_counts = {}
    for c in candidates:
        stage = c.pipeline_stage.value
        stage_counts[stage] = stage_counts.get(stage, 0) + 1

    return {
        "role": {"id": role.id, "title": role.title, "description": role.description,
                 "experience_level": role.experience_level.value,
                 "headcount_target": role.headcount_target},
        "total_candidates": len(candidates),
        "stage_counts": stage_counts,
    }
