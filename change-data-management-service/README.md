Install dependencies:
```bash
pip install uv
cd vietful-inventory-service
uv sync
```

Run data base container (in root directory):

```bash
docker compose up -d vietful_postgres
```

Run dev:

```bash
uv run fastapi dev
```

