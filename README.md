# PyFlow Orchestrator

A Python-based Workflow Orchestration Platform that automates task execution using Directed Acyclic Graphs (DAGs).

## Project Overview

PyFlow Orchestrator is designed to manage and execute workflows efficiently. It supports task dependencies, automatic retries, scheduled execution, backfilling, execution monitoring, workflow history, and failure alerts.

The platform provides REST API endpoints using FastAPI and an interactive monitoring dashboard to track workflow execution in real time.

## Key Features

- **DAG-Based Execution:** Executes tasks in the correct dependency order.
- **Dependency Management:** Ensures dependent tasks run only when prerequisites succeed.
- **Retry Mechanism:** Automatically retries failed tasks.
- **Workflow Scheduling:** Schedules workflows for future execution.
- **Backfilling:** Executes workflows for a specified date range.
- **Execution Monitoring:** Tracks task status, progress, and execution time.
- **Workflow History:** Stores previous workflow execution records.
- **Failure Handling:** Skips dependent tasks when prerequisites fail.
- **Alert System:** Generates alerts when workflow execution fails.
- **Interactive Dashboard:** Displays workflow status, task monitoring, execution timelines, logs, and recent history.
- **Workflow Controls:** Supports starting, pausing, and resuming workflow execution.
- **REST API:** Provides endpoints through FastAPI and Swagger UI.

## Screenshots

### PyFlow API Documentation
![PyFlow Swagger UI](screenshots/pyflow-swagger.png)

### Successful Workflow Execution
![Workflow Execution Success](screenshots/workflow-success.png)

### Live Workflow Monitoring Dashboard
![PyFlow Monitoring Dashboard](screenshots/dashboard-success.png)

## Technology Stack

- Python
- FastAPI
- Uvicorn
- PyYAML
- APScheduler
- Pydantic
- HTML
- CSS
- JavaScript
- Pytest
- JSON

## Project Structure

```text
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
│   │   └── main.py
│   │
│   ├── dashboard/
│   │   ├── index.html
│   │   ├── dashboard.js
│   │   └── style.css
│   │
│   ├── requirements.txt
│   └── other utility and test scripts
│
├── tests/
│   ├── test_dag_engine.py
│   └── test_workflow_loader.py
│
├── workflows/
│   └── example.yaml
│
├── screenshots/
│   ├── pyflow-swagger.png
│   └── workflow-success.png
│   └── dashboard-success.png
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ikaran830-ctrl/PyFlow-Orchestrator.git
```

### 2. Navigate to the Project Directory

```bash
cd PyFlow-Orchestrator
```

### 3. Navigate to the Backend Directory

```bash
cd backend
```

### 4. Create a Virtual Environment

```bash
python -m venv venv
```

### 5. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 6. Install Dependencies

```bash
pip install -r requirements.txt
```

### 7. Start the Application

```bash
uvicorn app.main:app --reload
```

## Access the Application

Once the server starts, access:

- **Application:** http://127.0.0.1:8000
- **Health Check:** http://127.0.0.1:8000/health
- **Swagger API Documentation:** http://127.0.0.1:8000/docs
- **Monitoring Dashboard:** http://127.0.0.1:8000/dashboard/

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Health check |
| POST | `/workflows/run` | Execute a workflow |
| POST | `/workflows/pause` | Pause workflow execution |
| POST | `/workflows/resume` | Resume workflow execution |
| GET | `/workflows/logs` | View workflow execution logs |
| GET | `/workflows/control` | View workflow control status |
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

## Monitoring Dashboard

The interactive dashboard provides:

- Workflow execution overview.
- Start, pause, and resume controls.
- Task execution status monitoring.
- Workflow progress tracking.
- Gantt chart for task execution timelines.
- Real-time workflow logs.
- Recent workflow execution history.

## Testing

Automated tests are implemented using Pytest.

The project includes tests for:

- Valid and invalid task dependencies.
- Topological sorting.
- Circular dependency detection.
- Independent task execution.
- Valid workflow YAML loading.
- Invalid YAML handling.
- Missing workflow files.
- Workflow scheduler execution.

### Run Automated Tests

From the project root directory, activate the virtual environment and execute:

```bash
pytest -v
```

**Latest Test Results:** 9 tests passed successfully.

## Future Enhancements

- Database integration using PostgreSQL.
- Distributed task execution using Celery and Redis.
- User authentication and role-based access.
- Email notifications for workflow failures.

## Project Status

Core workflow orchestration features, API endpoints, interactive monitoring dashboard, and automated testing have been implemented.

## Author

Developed as a Python Development project.