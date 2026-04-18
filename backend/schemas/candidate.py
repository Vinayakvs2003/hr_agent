from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from datetime import datetime
from db.models import PipelineStage, ExperienceLevel


class RoleCreate(BaseModel):
    title: str
    description: str
    experience_level: ExperienceLevel
    headcount_target: int = 1
    required_skills: List[str] = []


class RoleOut(RoleCreate):
    id: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateOut(BaseModel):
    id: str
    name: str
    email: str
    phone: Optional[str]
    role_id: str
    pipeline_stage: PipelineStage
    ats_score: Optional[float]
    ats_reasoning: Optional[str]
    technical_score: Optional[float]
    hr_screening_data: Optional[Any]
    availability: Optional[Any]
    meeting_link: Optional[str]
    interview_scheduled_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class InterviewQAOut(BaseModel):
    id: str
    candidate_id: str
    question: str
    answer: Optional[str]
    score: Optional[float]
    reasoning: Optional[str]
    time_taken_seconds: Optional[int]
    question_index: int

    class Config:
        from_attributes = True


class AvailabilitySubmit(BaseModel):
    candidate_id: str
    slots: List[str]  # ISO datetime strings


class StageUpdate(BaseModel):
    candidate_id: str
    stage: PipelineStage


class ChatMessage(BaseModel):
    message: str
    session_id: str
