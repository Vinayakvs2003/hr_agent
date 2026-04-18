import enum
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime,
    ForeignKey, Text, Enum as SAEnum, JSON
)
from sqlalchemy.orm import relationship
from db.base import Base


class PipelineStage(str, enum.Enum):
    APPLIED = "applied"
    ATS_PASSED = "ats_passed"
    ATS_REJECTED = "ats_rejected"
    TECHNICAL_INTERVIEW = "technical_interview"
    HR_SCREENING = "hr_screening"
    INTERVIEW_SCHEDULED = "interview_scheduled"
    HIRED = "hired"
    REJECTED = "rejected"


class ExperienceLevel(str, enum.Enum):
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"


class Role(Base):
    __tablename__ = "roles"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    experience_level = Column(SAEnum(ExperienceLevel), nullable=False)
    headcount_target = Column(Integer, default=1)
    required_skills = Column(JSON, default=list)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    candidates = relationship("Candidate", back_populates="role")


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    role_id = Column(String, ForeignKey("roles.id"), nullable=False)
    resume_text = Column(Text, nullable=True)
    resume_filename = Column(String, nullable=True)
    pipeline_stage = Column(SAEnum(PipelineStage), default=PipelineStage.APPLIED)
    ats_score = Column(Float, nullable=True)
    ats_reasoning = Column(Text, nullable=True)
    technical_score = Column(Float, nullable=True)
    hr_screening_data = Column(JSON, nullable=True)
    availability = Column(JSON, nullable=True)
    meeting_link = Column(String, nullable=True)
    interview_scheduled_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    role = relationship("Role", back_populates="candidates")
    interview_qa = relationship("InterviewQA", back_populates="candidate")
    email_logs = relationship("EmailLog", back_populates="candidate")


class InterviewQA(Base):
    __tablename__ = "interview_qa"

    id = Column(String, primary_key=True)
    candidate_id = Column(String, ForeignKey("candidates.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    score = Column(Float, nullable=True)
    reasoning = Column(Text, nullable=True)
    time_taken_seconds = Column(Integer, nullable=True)
    question_index = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    candidate = relationship("Candidate", back_populates="interview_qa")


class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(String, primary_key=True)
    candidate_id = Column(String, ForeignKey("candidates.id"), nullable=False)
    email_type = Column(String, nullable=False)  # rejection, interview_invite, confirmation
    recipient = Column(String, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    success = Column(Boolean, default=True)

    candidate = relationship("Candidate", back_populates="email_logs")
