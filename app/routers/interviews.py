from fastapi import APIRouter, HTTPException, status, Depends, Path
from typing import Annotated
from app.services.interview_service import InterviewService
from app.dependencies import get_int_service
from app.schemas.interview import (
    InterviewCreate,
    InterviewResponse,
    InterviewStatusUpdate,
    InterviewUpdate,
    ScheduleInterviewRequest,
    ScheduleInterviewResponse,
)
from app.exceptions import (
    ApplicationNotFoundError,
    InvalidInterviewStatusTransitionError,
    InterviewNotFoundError,
    ApplicationNotEligibleForInterviewError,
    DuplicateInterviewRoundError,
    InvalidInterviewScheduleError,
    InvalidApplicationStatusTransitionError,
)

router = APIRouter(prefix="/interviews", tags=["Interviews"])
router1 = APIRouter(tags=["Interviews"])


ServiceDep = Annotated[InterviewService, Depends(get_int_service)]


@router.get("", response_model=list[InterviewResponse])
def get_all(service: ServiceDep):
    return service.get_all()


@router.get("/{interview_id}", response_model=InterviewResponse)
def get_by_id(interview_id: int, service: ServiceDep):
    try:
        return service.get_by_id(interview_id)

    except InterviewNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router1.get(
    "/applications/{app_id}/interviews", response_model=list[InterviewResponse]
)
def get_by_application_id(app_id: int, service: ServiceDep):
    try:
        return service.get_by_application_id(app_id)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
def create(
    interview: InterviewCreate,
    service: ServiceDep,
):
    try:
        return service.create(interview)
    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ApplicationNotEligibleForInterviewError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except InvalidInterviewScheduleError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(e)
        )
    except DuplicateInterviewRoundError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router1.post(
    "/applications/{app_id}/schedule-interview",
    response_model=ScheduleInterviewResponse,
    status_code=status.HTTP_201_CREATED,
)
def schedule_interview(
    app_id: Annotated[int, Path(gt=0)],
    interview: ScheduleInterviewRequest,
    service: ServiceDep,
):
    try:
        return service.schedule_interview(app_id, interview)

    except ApplicationNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e

    except (
        ApplicationNotEligibleForInterviewError,
        DuplicateInterviewRoundError,
        InvalidApplicationStatusTransitionError,
    ) as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from e

    except InvalidInterviewScheduleError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(e),
        ) from e


@router.put("/{interview_id}", response_model=InterviewResponse)
def update(
    interview_id: int,
    interview: InterviewUpdate,
    service: ServiceDep,
):
    try:
        return service.update(interview_id, interview)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InterviewNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InvalidInterviewStatusTransitionError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except InvalidInterviewScheduleError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(e)
        )
    except DuplicateInterviewRoundError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.patch("/{interview_id}/status", response_model=InterviewResponse)
def update_status(
    interview_id: int,
    updated_status: InterviewStatusUpdate,
    service: ServiceDep,
):
    try:
        return service.update_status(interview_id, updated_status.status)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InterviewNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InvalidInterviewStatusTransitionError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{interview_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(interview_id: int, service: ServiceDep):
    try:
        service.delete(interview_id)

    except InterviewNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# @router.delete("/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_by_application_id(app_id: int, service: ServiceDep):
#     try:
#         service.delete_by_application_id(app_id)
#     except ApplicationNotFoundError as e:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
