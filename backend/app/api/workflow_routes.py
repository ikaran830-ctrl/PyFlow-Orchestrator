from fastapi import APIRouter, HTTPException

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
# 1. Run Workflow
# --------------------------------------------------

@router.post("/run", response_model=WorkflowRunResponse)
def run_workflow():

    try:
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

        executor.execute()

        workflow_status = (
            "Failed"
            if "Failed" in executor.status.values()
            else "Success"
        )

        message = (
            "Workflow execution failed."
            if workflow_status == "Failed"
            else "Workflow executed successfully."
        )

        return {
            "message": message,
            "workflow_name": workflow["name"],
            "task_status": executor.status,
            "execution_times": executor.monitor.get_execution_times(),
            "progress": executor.monitor.get_progress()
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# 2. Get Workflow History
# --------------------------------------------------

@router.get("/history", response_model=WorkflowHistoryResponse)
def get_workflow_history():

    history = WorkflowHistory()

    return {
        "workflow_history": history.get_history()
    }


# --------------------------------------------------
# 3. Get Latest Workflow Execution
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
# 4. Get Workflow History by Status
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
# 5. Get Task History by Status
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
# 6. Run Backfill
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
