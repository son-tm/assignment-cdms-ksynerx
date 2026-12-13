
from app.db.session import AsyncSessionLocal
import httpx
from urllib.parse import urlencode
from app.services.db_service import DbService

class ScheduleService:
    @staticmethod
    async def retry_processing_event():

        async with AsyncSessionLocal() as db:
            try:
                result = await DbService.mark_events_retry(db)
                # print(result)
            except Exception:
                await db.rollback()
                raise
