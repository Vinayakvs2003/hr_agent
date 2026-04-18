import asyncio
import uuid
from datetime import datetime
from typing import Optional
import resend
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from config import settings
from db.models import EmailLog, Candidate


class EmailService:
    """Handles all outbound emails with duplicate-send prevention."""

    def __init__(self):
        resend.api_key = settings.resend_api_key

    async def _already_sent(self, db: AsyncSession, candidate_id: str, email_type: str) -> bool:
        result = await db.execute(
            select(EmailLog).where(
                EmailLog.candidate_id == candidate_id,
                EmailLog.email_type == email_type,
                EmailLog.success == True,
            )
        )
        return result.scalar_one_or_none() is not None

    async def _log(self, db: AsyncSession, candidate_id: str, email_type: str, recipient: str, success: bool):
        log = EmailLog(
            id=str(uuid.uuid4()),
            candidate_id=candidate_id,
            email_type=email_type,
            recipient=recipient,
            sent_at=datetime.utcnow(),
            success=success,
        )
        db.add(log)
        await db.commit()

    async def send_rejection(self, db: AsyncSession, candidate: Candidate) -> bool:
        if await self._already_sent(db, candidate.id, "rejection"):
            return True
        subject = f"Your application for {candidate.role.title} — Update"
        body = f"""
        <p>Dear {candidate.name},</p>
        <p>Thank you for applying for the <strong>{candidate.role.title}</strong> position.</p>
        <p>After reviewing your profile, we regret to inform you that we will not be moving forward with your application at this time.</p>
        <p>We appreciate your interest and wish you the best in your job search.</p>
        <p>Best regards,<br>HR Team</p>
        """
        success = await self._send(candidate.email, subject, body)
        await self._log(db, candidate.id, "rejection", candidate.email, success)
        return success

    async def send_interview_confirmation(
        self, db: AsyncSession, candidate: Candidate, meeting_link: str, scheduled_at: str
    ) -> bool:
        if await self._already_sent(db, candidate.id, "confirmation"):
            return True

        candidate_subject = f"Interview Scheduled — {candidate.role.title}"
        candidate_body = f"""
        <p>Dear {candidate.name},</p>
        <p>Congratulations! Your interview for <strong>{candidate.role.title}</strong> has been scheduled.</p>
        <p><strong>Date & Time:</strong> {scheduled_at}</p>
        <p><strong>Meeting Link:</strong> <a href="{meeting_link}">{meeting_link}</a></p>
        <p>Please be on time. Good luck!</p>
        <p>Best regards,<br>HR Team</p>
        """

        hr_subject = f"Interview Scheduled: {candidate.name} — {candidate.role.title}"
        hr_body = f"""
        <p>An interview has been scheduled.</p>
        <p><strong>Candidate:</strong> {candidate.name} ({candidate.email})</p>
        <p><strong>Role:</strong> {candidate.role.title}</p>
        <p><strong>Date & Time:</strong> {scheduled_at}</p>
        <p><strong>Meeting Link:</strong> <a href="{meeting_link}">{meeting_link}</a></p>
        """

        results = await asyncio.gather(
            self._send(candidate.email, candidate_subject, candidate_body),
            self._send(settings.hr_email, hr_subject, hr_body),
            return_exceptions=True,
        )
        success = all(r is True for r in results)
        await self._log(db, candidate.id, "confirmation", candidate.email, success)
        return success

    async def _send(self, to: str, subject: str, html: str) -> bool:
        try:
            resend.Emails.send({
                "from": f"HR Team <{settings.hr_email}>",
                "to": to,
                "subject": subject,
                "html": html,
            })
            return True
        except Exception as e:
            print(f"Email send failed: {e}")
            return False
