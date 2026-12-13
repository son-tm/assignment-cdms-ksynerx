import random
import uuid
from datetime import datetime, timezone
from locust import HttpUser, LoadTestShape, between, task



class InventoryCDMSUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(97)
    def update_product(self):
        product_id = random.randint(1, 20)

        payload = {
            "product_name": f"Spike test change product name {random.randint(0, 100)}",
            "num_days_export_before_exp_date": random.randint(0, 1000),
        }
        self.client.patch(
            f"/api/v1/products/{product_id}",
            json=payload,
            name="/api/v1/products/{id} [PATCH]",
        )

    @task(3)
    def create_duplicate(self):
        self.client.get(
            "/api/v1/product-events/create-a-duplicate",
            name="/api/v1/product-events/create-a-duplicate [GET]",
        )


class SpikeTestShape(LoadTestShape):

    stages = [
        {"duration": 20, "users": 10, "spawn_rate": 5},
        {"duration": 50, "users": 200, "spawn_rate": 100},
        {"duration": 90, "users": 10, "spawn_rate": 50},
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
        return None