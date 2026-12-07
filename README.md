# PyFlow Orchestrator

A Python-based Workflow Orchestration Platform that automates task execution using Directed Acyclic Graphs (DAGs).

## Project Overview

PyFlow Orchestrator is designed to manage and execute workflows efficiently. It supports task dependencies, automatic retries, scheduled execution, backfilling, execution monitoring, workflow history, and failure alerts.

The project provides REST API endpoints using FastAPI to execute and monitor workflows.

## Key Features

- **DAG-Based Execution:** Executes tasks in the correct dependency order.
- **Dependency Management:** Ensures dependent tasks run only when their prerequisites succeed.
- **Retry Mechanism:** Automatically retries failed tasks.
- **Workflow Scheduling:** Schedules workflows for future execution.
- **Backfilling:** Executes workflows for a specified date range.
- **Execution Monitoring:** Tracks task status, progress, and execution time.
- **Workflow History:** Stores previous workflow execution records.
- **Failure Handling:** Skips dependent tasks when prerequisites fail.
- **Alert System:** Generates alerts when workflow execution fails.
- **REST API:** Provides endpoints through FastAPI and Swagger UI.

## Screenshots

### PyFlow API Documentation
![PyFlow Swagger UI](screenshots/pyflow-swagger.png)

### Successful Workflow Execution
![Workflow Execution Success](screenshots/workflow-success.png)

## Technology Stack

- Python
- FastAPI
- Uvicorn
- PyYAML
- NetworkX
- APScheduler
- Pydantic
- JSON

## Project Structure
```
PyFlow/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── __init__.py
│   │   └── main.py
│   ├── requirements.txt
│   ├── run_scheduled_workflow.py
│   ├── run_workflow.py
│   ├── test_alerts.py
│   ├── test_backfill.py
│   ├── test_dag.py
│   ├── test_executor.py
│   ├── test_failure.py
│   ├── test_loader.py
│   ├── test_monitoring.py
│   ├── test_retry.py
│   ├── test_retry_config.py
│   ├── test_scheduler.py
│   ├── view_history.py
│   └── workflow_history.json
│
├── screenshots/
│   ├── pyflow-swagger.png
│   └── workflow-success.png
├── tests/
├── workflows/
│   └── example.yaml
│
└── README.md
```
## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ikaran830-ctrl/PyFlow-Orchestrator.git
```

### 2. Navigate to the backend directory

```bash
cd PyFlow-Orchestrator/backend
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

## Access the Application

Once the server starts, access:

- **Application:** http://127.0.0.1:8000
- **Health Check:** http://127.0.0.1:8000/health
- **Swagger API Documentation:** http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Health check |
| POST | `/workflows/run` | Execute a workflow |
| GET | `/workflows/history` | View workflow history |
| GET | `/workflows/latest` | View latest execution |
| GET | `/workflows/history/status/{status}` | Filter history by status |
| GET | `/workflows/history/task/{task_id}/status/{status}` | Filter history by task status |
| POST | `/workflows/backfill` | Execute workflow backfills |

## Workflow Execution

The example workflow contains four tasks:

1. **Extract:** Extracts data from a source.
2. **Transform:** Transforms the extracted data.
3. **Validate:** Validates the processed data.
4. **Load:** Loads the validated data into a destination.

The workflow uses dependencies to ensure tasks execute in the correct order.

## Testing

The project has been tested for:

- DAG execution and dependency validation.
- Circular dependency detection.
- Unknown dependency handling.
- Task retry functionality.
- Workflow scheduling.
- Task failure and skipping.
- Execution time and progress monitoring.
- Workflow history storage.
- Backfill success and failure handling.
- Automatic failure alerts.
- FastAPI endpoint responses and error handling.

## Future Enhancements

- Database integration using PostgreSQL.
- Distributed task execution using Celery and Redis.
- Interactive workflow monitoring dashboard.
- User authentication and role-based access.
- Email notifications for workflow failures.

## Project Status

Core workflow orchestration features and API testing have been implemented.

## Author

Developed as a Python Development project.