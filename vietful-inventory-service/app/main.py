from fastapi import FastAPI
from app.api.router import api_router
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from contextlib import asynccontextmanager
from app.db.session import engine
from app.services.schedule_service import ScheduleService
from fastapi.middleware.cors import CORSMiddleware

scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):

    scheduler.add_job(
        ScheduleService.retry_processing_event,
        trigger=IntervalTrigger(minutes=1),
        id="retry_processing_event_job",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    print('Started retry_processing_event_job')

    try:
        yield
    finally:
        scheduler.shutdown(wait=False)
        await engine.dispose()

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix="/api/v1")
