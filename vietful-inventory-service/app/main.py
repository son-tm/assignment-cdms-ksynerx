from fastapi import FastAPI, Request, Depends
from app.api.router import api_router
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from contextlib import asynccontextmanager
from app.db.session import engine
from app.services.schedule_service import ScheduleService
from fastapi.middleware.cors import CORSMiddleware
from collections import deque
import time
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.db_service import DbService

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
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

metrics_state = {
    "in_flight": 0,
    "peak_in_flight": 0,
    "total_requests": 0,
    "recent_durations_ms": deque(maxlen=200),
}

@app.middleware("http")
async def track_request_metrics(request: Request, call_next):

    if request.url.path == "/metrics":
        return await call_next(request)

    metrics_state["in_flight"] += 1
    metrics_state["peak_in_flight"] = max(
        metrics_state["peak_in_flight"], metrics_state["in_flight"]
    )
    start = time.perf_counter()

    try:
        response = await call_next(request)
        return response
    finally:
        duration_ms = (time.perf_counter() - start) * 1000
        metrics_state["in_flight"] -= 1
        metrics_state["total_requests"] += 1
        metrics_state["recent_durations_ms"].append(duration_ms)

@app.get("/metrics")
async def get_metrics(db: AsyncSession = Depends(get_db)):
    durations = list(metrics_state["recent_durations_ms"])
    avg_ms = sum(durations) / len(durations) if durations else 0.0
    duplicate_stats = await DbService.get_outbox_event_stats(db)

    return {
        "in_flight": metrics_state["in_flight"],
        "peak_in_flight": metrics_state["peak_in_flight"],
        "total_requests": metrics_state["total_requests"],
        "avg_response_ms": round(avg_ms, 2),
        **duplicate_stats
    }

app.include_router(api_router, prefix="/api/v1")
