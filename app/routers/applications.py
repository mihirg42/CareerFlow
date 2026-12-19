from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Annotated
from app.dependencies import get_app_service

from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatusUpdate,
    ApplicationResponse,
    ApplicationListQuery,
    PaginatedApplicationResponse,
)

from app.services.application_service import ApplicationService

from app.exceptions import (
    ApplicationNotFoundError,
    InvalidApplicationStatusTransitionError,
)

router = APIRouter(prefix="/applications", tags=["Applications"])

ServiceDep = Annotated[ApplicationService, Depends(get_app_service)]


@router.get("", response_model=PaginatedApplicationResponse)
def get_all(
    service: ServiceDep,
    query: Annotated[ApplicationListQuery, Query()],
):
    items, total = service.get_all(query)

    return PaginatedApplicationResponse(
        items=items,
        total=total,
        page=query.page,
        page_size=query.page_size,
    )


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_by_id(application_id: int, service: ServiceDep):
    try:
        return service.get_by_id(application_id)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED
)
def create(
    application: ApplicationCreate,
    service: ServiceDep,
):
    return service.create(application)


@router.put("/{application_id}", response_model=ApplicationResponse)
def update(
    application_id: int,
    application: ApplicationUpdate,
    service: ServiceDep,
):
    try:
        return service.update(application_id, application)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    except InvalidApplicationStatusTransitionError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.patch("/{application_id}/status", response_model=ApplicationResponse)
def update_status(
    application_id: int,
    application: ApplicationStatusUpdate,
    service: ServiceDep,
):
    try:
        return service.update_status(application_id, application.status)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    except InvalidApplicationStatusTransitionError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(application_id: int, service: ServiceDep):
    try:
        service.delete(application_id)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
