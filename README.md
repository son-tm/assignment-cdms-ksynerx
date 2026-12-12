This is a repository for demo a hange Data Management Service. Below is how I analyzed the requirements and steps of implement.

The goal of this assignment is to develop a prototype of a simple Change Data Management Service
(CDMS) for storing only changes of data, including:

- emulating a real inventory service (with limited features).
- developing a change data service with different update mechanisms.
- implementing exactly once change with possible failure handles.
performing tests under spike loads.

To do list:
- Emulating Vietful Inventory Service: 
  - Create FastAPI server to provide API
  - Emulating Vietful Inventory Product table. Save Pydantic schema and SqlAlchemy model.
  - Using Alembic library for creating database, initial fake data and data versioning. 
  - Write API for create, list, update product. This is enough for demonstrate how data changes.
  - Write bussiness login in services. Using dependency injection for database connection
  - Design outbox table for save change event on product. Write api for other service can read change events.
  - Build service to container
  - Write test for inventory service with Pytest.
  - Load test with Locus test library.
- Create Change Data Management Service:
  - Create FastAPI server to provide API and design schema for change database.
  - For querying data via pre-defined scheduled intervals: We need a cronjob like apscheduler library. But to avoid lost update from inventory, our inventory servive need Transaction outbox. That is why we create product_changes schema in inventory service. Add new record to product_changes in the same transaction with update, create queries.
  - receiving data via webhook callbacks:
  Create a API for EmulatingCallbackClient services call as a webhook URL. Receive data then validation and insert to change database.
  - receiving data via excel files uploaded via REST API:
  Create a API for upload excel file, validation and insert to change database. 
  - Build service to container
