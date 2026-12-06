from datetime import date
from pydantic import BaseModel


class WorkflowRunResponse(BaseModel):
    message: str
    workflow_name: str
    task_status: dict[str, str]
    execution_times: dict[str, float]
    progress: float


class WorkflowHistoryRecord(BaseModel):
    workflow_name: str
    execution_date: str
    status: str
    task_status: dict[str, str]
    execution_times: dict[str, float]

class WorkflowHistoryResponse(BaseModel):
    workflow_history: list[WorkflowHistoryRecord]

class LatestWorkflowResponse(BaseModel):
    latest_execution: WorkflowHistoryRecord

class WorkflowStatusHistoryResponse(BaseModel):
    status: str
    count: int
    workflow_history: list[WorkflowHistoryRecord]

class BackfillRequest(BaseModel):
    start_date: date
    end_date: date


class BackfillResponse(BaseModel):
    message: str
    workflow_name: str
    start_date: date
    end_date: date
    total_runs: int
    successful_runs: int
    failed_runs: int