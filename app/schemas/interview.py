from enum import Enum
from pydantic import BaseModel, Field, HttpUrl, AwareDatetime
from app.schemas.application import ApplicationResponse


class InterviewType(str, Enum):
    HR = "HR"
    TECHNICAL = "TECHNICAL"
    MANAGERIAL = "MANAGERIAL"
    SYSTEM_DESIGN = "SYSTEM_DESIGN"
    OTHER = "OTHER"


class InterviewStatus(str, Enum):
    SCHEDULED = "SCHEDULED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class InterviewBase(BaseModel):
    round_number: int = Field(gt=0)
    interview_type: InterviewType
    scheduled_at: AwareDatetime
    duration_minutes: int = Field(gt=0)
    meeting_url: HttpUrl | None = None
    interviewer_name: str | None = None
    feedback: str | None = None


class InterviewCreate(InterviewBase):
    application_id: int = Field(gt=0)


class InterviewUpdate(InterviewBase):
    status: InterviewStatus


class InterviewStatusUpdate(BaseModel):
    status: InterviewStatus


class InterviewResponse(InterviewBase):
    id: int
    status: InterviewStatus
    application_id: int = Field(gt=0)
    created_at: AwareDatetime
    updated_at: AwareDatetime


class ScheduleInterviewRequest(InterviewBase):
    pass


class ScheduleInterviewResponse(BaseModel):
    application: ApplicationResponse
    interview: InterviewResponse
