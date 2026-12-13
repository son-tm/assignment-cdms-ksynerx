
# This is a repository for demo a change Data Management Service.

Run project:
```bash
docker compose up --build -d
```
UI fronten demo at:
```bash
http://localhost:5173/
```

Locust spike test at:
```bash
http://localhost:8089/
```



## Targets
The goal of this assignment is to develop a prototype of a simple Change Data Management Service
(CDMS) for storing only changes of data, including:

- emulating a real inventory service (with limited features).
- developing a change data service with different update mechanisms.
- implementing exactly once change with possible failure handles.
performing tests under spike loads.



## Implemented features:
- Emulating Vietful Inventory Service: 
  - Using FastAPI server to provide API
  - Emulating Vietful Inventory Product table. Save Pydantic schema and SqlAlchemy model.
  - Using Alembic library for creating database, initial fake data and data versioning. 
  - Transaction outbox table for save change event on product. Write api for other service can read change events.
  - Load test with Locus test library.
- Create Change Data Management Service:
  - Using FastAPI server to provide API for change database.
  - Polling data from inventory and save to change data
  - Avoid duplicate event
- Fronent for demo:
  - Display metrics
  - Start spike test with locust
  - View latest envent changes

  ![alt text](system-image.jpg)

## Not complete:
- Developing a change data service with different update mechanisms. I only have enough time to implement transactional outbox modethod.



## Analysis and implementation
| Problem | Solution | What is considered |
| --- | --- | --- |
| How to save updated data  in inventory service | Create a transactional outbox table for saving update data. At the same time update the product, we add new record to outbox table. So even the CDMS not process the changes we won't lose them, | I considered using CDC Debezium to cacth change events in Product table then send the event to Kafka message queue and CDMS will consume the task. I know that using CDC will reduce workload for datbase, but we only know about the state before and after of data, not about orther bussines data like *"why data changed"*. Another reason is this inventory service not have to much workload so using transactional oubox is still good.|
| How to avoid old data and duplicated data| Create a idempotency id for each update event in inventory service. Before CDMS save the event check the idempotency id constrain to by pass the duplicated event. |  |
| How to retry a missed event | Using retry and dead letter in transactional outbox. Create a status "PENDING", "PROCESSING" if event process take along time (5mins) we change status to "PENDING" and increase retry. Mark as "FAILED" when excced the max retry. | I considered using Kafke to create task and manage task life cycle with build-in retry and dead letter of Kafka. But i choose using data base table to avoid Kafka and CDC machine  is dead. So that, i need no manage the retry by myself, basically it is a trade-off.  |
| CDMS should work correctly under failures of CDMS, Vietful, databases, and machine hostingCDC | Only update transactional outbox status to "PROCESSED" when data was save to change database successfully. If any error when adding data to CDMS and updating status for Vietful inventory, we will retry them and update status later, may be duplicate will occur but we handle it already.| If CDMS down, event still in Vietful inventory. If Vietful inventory down, event not complete will retry later when inventory up again. If databse was down, data ingestion will fail and retry later. We can aplly circuit breaker partten for CDMS when database down to prevent get to much request |
| Test with spike and concurrent data processing mechanisms| Run test with difference stages from low spaw rate to high rate then medium rate. Adding 3% duplicate request by re-send a processed events. Also observe the metric of flight request, average response time, error count. That is why i use Locust to wrire test and view the report. |  |


## Load test result
You can read in Locust_report.html

Or you can run load test by your selft at http://localhost:8089/ and view the metric of system with UI at http://localhost:5173/

## Open sourced libraries
| Library | Reason to use |
| --- | --- |
| FastAPI | Rapidly build and deploy a server. High performance with event loop. Flexibility to chose orther plugin for database and user authentication management. Using pydantic to validate request. Dependences injection and life cycle managenment with lifespan.|
| SQLAlchemy | Adapt with many database. ORM and transactional query supported|
| Alembic | Create data versioning, combination with SQLAchemy|
| APScheduler | Create schedule job, manage instance and avoid duplicate job|
| APScheduler | Create schedule job, manage instance and avoid duplicate job|
| Locust | Create test with many stages, adjust spaw-rate, create report and chart. UI for run test is supported|
| ReactJS | Quickly develop a UI website using Client side rendering. React have alot of UI library supported. Enough for demo.|
| Tanstack query, Axios | Automatic chaing and build-in manage status from htpps request|
| Shadcn, tailwindcss | Good UI component. Open to modify and custom component.|



