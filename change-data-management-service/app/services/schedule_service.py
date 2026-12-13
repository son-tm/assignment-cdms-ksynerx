
from app.db.session import engine, AsyncSessionLocal
from sqlalchemy import text
import httpx
from app.config import settings
from urllib.parse import urlencode
from app.services.db_service import DbService
from app.schemas  import DataChangeLogCreate

class ScheduleService:
    @staticmethod
    async def poll_changes_job():
        http_client = httpx.AsyncClient(timeout=10.0)
        params = {
            "status": "PENDING",
            "page_index":0,
            "page_size":100,
        }
        inventory_url = settings.INVENTORY_URL
        poll_changes_url = inventory_url+"/api/v1/product-events/?"+urlencode(params)
        # print(inventory_url)

        resp = await http_client.get(poll_changes_url)
        resp = resp.json()
        list_of_change = [ DataChangeLogCreate(
            source_service = "vietful-inventory-service",
            source_event_id = str(item["event_id"]),
            entity_type = item["aggregate_type"],
            entity_id = str(item["aggregate_id"]),
            operation = item["event_type"],
            changed_fields = item["payload"].keys(),
            delta_payload = item["payload"],
            occurred_at = item["created_at"]
        ) for item in resp["items"]]
        # print(list_of_change)

        event_id_list = []
        async with AsyncSessionLocal() as db:
            try:
                event_id_list = await DbService.create_change_log_batch(db, list_of_change)
                print(event_id_list)
            except Exception:
                await db.rollback()
                raise

        mark_as_processed_url = inventory_url+"/api/v1/product-events/mark-as-processed"
        resp = await http_client.put(mark_as_processed_url,json={"event_ids": event_id_list})
        resp = resp.json()
        print(resp)