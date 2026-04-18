import uuid
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.base import get_db
from db.models import Candidate, Role, PipelineStage
from schemas.candidate import CandidateOut, AvailabilitySubmit
from agents.ats_agent import ats_agent
from services.resume_parser import ResumeParser
from services.email_service import EmailService
from services.rag_service import rag_service

router = APIRouter(prefix="/candidates", tags=["candidates"])
email_service = EmailService()


@router.post("/apply", response_model=dict)
async def apply(
    role_id: str = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    resume: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    # Parse resume
    file_bytes = await resume.read()
    resume_text = await ResumeParser.parse(file_bytes, resume.filename)

    # Create candidate record
    candidate_id = str(uuid.uuid4())
    candidate = Candidate(
        id=candidate_id,
        name=name,
        email=email,
        phone=phone,
        role_id=role_id,
        resume_text=resume_text,
        resume_filename=resume.filename,
        pipeline_stage=PipelineStage.APPLIED,
    )
    db.add(candidate)
    await db.commit()
    await db.refresh(candidate)

    # Run ATS agent
    ats_result = await ats_agent.run(db, candidate_id, role_id, resume_text, name, email)

    # Send rejection email if failed
    if not ats_result["passed"]:
        await db.refresh(candidate)
        await email_service.send_rejection(db, candidate)

    return {
        "candidate_id": candidate_id,
        "ats_score": ats_result["ats_score"],
        "passed": ats_result["passed"],
        "message": "Application submitted successfully.",
    }


@router.get("/{candidate_id}", response_model=CandidateOut)
async def get_candidate(candidate_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


@router.get("/", response_model=list[CandidateOut])
async def list_candidates(
    role_id: str = None,
    stage: str = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Candidate)
    if role_id:
        query = query.where(Candidate.role_id == role_id)
    if stage:
        query = query.where(Candidate.pipeline_stage == PipelineStage(stage))
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/availability", response_model=dict)
async def submit_availability(
    payload: AvailabilitySubmit,
    db: AsyncSession = Depends(get_db),
):
    from agents.scheduling_agent import scheduling_agent
    state = await scheduling_agent.run(db, payload.candidate_id, payload.slots)
    return {
        "meeting_link": state["meeting_link"],
        "scheduled_slot": state["selected_slot"],
        "emails_sent": state["emails_sent"],
    }
