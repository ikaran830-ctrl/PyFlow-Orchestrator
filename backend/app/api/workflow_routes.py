from fastapi import APIRouter, HTTPException
from threading import Thread, Lock

from app.services.workflow_loader import WorkflowLoader
from app.services.workflow_executor import WorkflowExecutor
from app.services.history import WorkflowHistory
from app.services.backfill import BackfillService

from app.schemas.workflow_schemas import (
    WorkflowRunResponse,
    WorkflowHistoryResponse,
    LatestWorkflowResponse,
    WorkflowStatusHistoryResponse,
    BackfillRequest,
    BackfillResponse
)

from app.services.tasks import (
    extract_data,
    transform_data,
    validate_data,
    load_data
)


router = APIRouter(
    prefix="/workflows",
    tags=["Workflows"]
)


FUNCTIONS = {
    "extract_data": extract_data,
    "transform_data": transform_data,
    "validate_data": validate_data,
    "load_data": load_data
}


# --------------------------------------------------
# ACTIVE WORKFLOW MANAGEMENT
# --------------------------------------------------

active_executor = None
workflow_state = "Idle"
workflow_name = None
workflow_lock = Lock()


# --------------------------------------------------
# BACKGROUND WORKFLOW EXECUTION
# --------------------------------------------------

def execute_workflow_in_background(executor):

    global workflow_state

    try:
        executor.execute()

        with workflow_lock:
            workflow_state = "Completed"

    except Exception as error:

        print(f"Workflow execution error: {error}")

        with workflow_lock:
            workflow_state = "Failed"


# --------------------------------------------------
# 1. Run Workflow
# --------------------------------------------------

@router.post("/run", response_model=WorkflowRunResponse)
def run_workflow():

    global active_executor, workflow_state, workflow_name

    try:

        with workflow_lock:

            if workflow_state in ["Running", "Paused"]:
                raise HTTPException(
                    status_code=409,
                    detail="A workflow is already running."
                )

            loader = WorkflowLoader("../workflows/example.yaml")
            workflow = loader.load()

            tasks = workflow["tasks"]

            for task in tasks:

                function_name = task.get("function")

                if function_name:

                    if function_name not in FUNCTIONS:
                        raise ValueError(
                            f"Unknown function: {function_name}"
                        )

                    task["function"] = FUNCTIONS[function_name]

            executor = WorkflowExecutor(
                tasks,
                workflow_name=workflow["name"]
            )

            active_executor = executor
            workflow_name = workflow["name"]
            workflow_state = "Running"

            thread = Thread(
                target=execute_workflow_in_background,
                args=(executor,),
                daemon=True
            )

            thread.start()

        return {
            "message": "Workflow execution started.",
            "workflow_name": workflow["name"],
            "task_status": executor.status,
            "execution_times": executor.monitor.get_execution_times(),
            "progress": executor.monitor.get_progress()
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# 2. Pause Workflow
# --------------------------------------------------

@router.post("/pause")
def pause_workflow():

    global workflow_state

    with workflow_lock:

        if active_executor is None:
            raise HTTPException(
                status_code=404,
                detail="No workflow has been started."
            )

        if workflow_state != "Running":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot pause workflow. Current state: {workflow_state}"
            )

        active_executor.pause()
        workflow_state = "Paused"

    return {
        "message": "Workflow pause requested.",
        "workflow_name": workflow_name,
        "status": workflow_state
    }


# --------------------------------------------------
# 3. Resume Workflow
# --------------------------------------------------

@router.post("/resume")
def resume_workflow():

    global workflow_state

    with workflow_lock:

        if active_executor is None:
            raise HTTPException(
                status_code=404,
                detail="No workflow has been started."
            )

        if workflow_state != "Paused":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot resume workflow. Current state: {workflow_state}"
            )

        active_executor.resume()
        workflow_state = "Running"

    return {
        "message": "Workflow resumed successfully.",
        "workflow_name": workflow_name,
        "status": workflow_state
    }


# --------------------------------------------------
# 4. Get Current Workflow Status
# --------------------------------------------------
@router.get("/logs")
def get_workflow_logs():

    if active_executor is None:
        return {"logs": []}

    return {
        "logs": active_executor.get_logs()
    }


@router.get("/control")
def get_workflow_control_status():

    if active_executor is None:
        return {
            "workflow_name": None,
            "status": "Idle",
            "task_status": {},
            "execution_times": {},
            "progress": 0,
            "task_timeline": []
        }

    return {
        "workflow_name": workflow_name,
        "status": workflow_state,
        "task_status": active_executor.status,
        "execution_times": active_executor.monitor.get_execution_times(),
        "progress": active_executor.monitor.get_progress(),
        "task_timeline": active_executor.monitor.get_task_timeline()
    }

# --------------------------------------------------
# 5. Get Workflow History
# --------------------------------------------------

@router.get("/history", response_model=WorkflowHistoryResponse)
def get_workflow_history():

    history = WorkflowHistory()

    return {
        "workflow_history": history.get_history()
    }


# --------------------------------------------------
# 6. Get Latest Workflow Execution
# --------------------------------------------------

@router.get("/latest", response_model=LatestWorkflowResponse)
def get_latest_workflow():

    history = WorkflowHistory()
    records = history.get_history()

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No workflow execution history found"
        )

    return {
        "latest_execution": records[-1]
    }


# --------------------------------------------------
# 7. Get Workflow History by Status
# --------------------------------------------------

@router.get(
    "/history/status/{status}",
    response_model=WorkflowStatusHistoryResponse,
    responses={
        400: {"description": "Invalid status. Use Success or Failed."}
    }
)
def get_workflow_history_by_status(status: str):

    history = WorkflowHistory()
    records = history.get_history()

    valid_statuses = ["Success", "Failed"]

    if status.lower() not in [s.lower() for s in valid_statuses]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status. Use Success or Failed."
        )

    filtered_records = [
        record
        for record in records
        if record["status"].lower() == status.lower()
    ]

    return {
        "status": status,
        "count": len(filtered_records),
        "workflow_history": filtered_records
    }


# --------------------------------------------------
# 8. Get Task History by Status
# --------------------------------------------------

@router.get(
    "/history/task/{task_id}/status/{status}",
    response_model=WorkflowStatusHistoryResponse,
    responses={
        400: {"description": "Invalid task status."},
        404: {"description": "Task not found in workflow history."}
    }
)
def get_task_history_by_status(task_id: str, status: str):

    history = WorkflowHistory()
    records = history.get_history()

    valid_statuses = [
        "Success",
        "Failed",
        "Skipped",
        "Pending",
        "Running"
    ]

    if status.lower() not in [s.lower() for s in valid_statuses]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status. Use Success, Failed, Skipped, Pending or Running."
        )

    valid_task_ids = set()

    for record in records:
        valid_task_ids.update(record["task_status"].keys())

    if task_id not in valid_task_ids:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{task_id}' not found in workflow history."
        )

    filtered_records = [
        record
        for record in records
        if record["task_status"].get(task_id, "").lower() == status.lower()
    ]

    return {
        "task_id": task_id,
        "status": status,
        "count": len(filtered_records),
        "workflow_history": filtered_records
    }


# --------------------------------------------------
# 9. Run Backfill
# --------------------------------------------------

@router.post(
    "/backfill",
    response_model=BackfillResponse,
    responses={
        400: {"description": "Start date cannot be after end date."}
    }
)
def run_backfill(request: BackfillRequest):

    backfill = BackfillService()

    tasks = [
        {
            "id": "extract",
            "function": extract_data,
            "retries": 1
        },
        {
            "id": "transform",
            "depends_on": ["extract"],
            "function": transform_data,
            "retries": 3
        },
        {
            "id": "validate",
            "depends_on": ["extract"],
            "function": validate_data,
            "retries": 2
        },
        {
            "id": "load",
            "depends_on": ["transform", "validate"],
            "function": load_data,
            "retries": 1
        }
    ]

    try:

        result = backfill.run_backfill(
            request.start_date,
            request.end_date,
            tasks
        )

        message = (
            "Backfill completed with failures."
            if result["failed_runs"] > 0
            else "Backfill completed successfully."
        )

        return {
            "message": message,
            "workflow_name": "example_workflow",
            "start_date": request.start_date,
            "end_date": request.end_date,
            "total_runs": result["total_runs"],
            "successful_runs": result["successful_runs"],
            "failed_runs": result["failed_runs"]
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )