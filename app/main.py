from fastapi import FastAPI
from app.routers.applications import router
from app.routers.interviews import (
    router as interview_router,
    router1 as application_interview_router,
)

app = FastAPI(
    title="CareerFlow",
    description="Job Application Management Platform",
    version="1.0.0",
)

app.include_router(router)
app.include_router(interview_router)
app.include_router(application_interview_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
