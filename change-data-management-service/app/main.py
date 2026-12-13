from fastapi import FastAPI
from app.api.router import api_router
from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.db.session import engine
from app.services.schedule_service import ScheduleService


scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):

    scheduler.add_job(
        ScheduleService.poll_changes_job,
        trigger=IntervalTrigger(seconds=10),
        id="poll_changes_job",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    print('Started poll_changes_job')

    try:
        yield
    finally:
        scheduler.shutdown(wait=False)
        await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(api_router, prefix="/api/v1")
