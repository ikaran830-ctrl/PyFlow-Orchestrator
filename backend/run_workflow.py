from app.services.workflow_loader import WorkflowLoader
from app.services.workflow_executor import WorkflowExecutor

from app.services.tasks import (
    extract_data,
    transform_data,
    validate_data,
    load_data
)


FUNCTIONS = {
    "extract_data": extract_data,
    "transform_data": transform_data,
    "validate_data": validate_data,
    "load_data": load_data
}


loader = WorkflowLoader("../workflows/example.yaml")
workflow = loader.load()

tasks = workflow["tasks"]

for task in tasks:
    function_name = task.get("function")

    if function_name:
        task["function"] = FUNCTIONS[function_name]


print(f"Workflow: {workflow['name']}")

executor = WorkflowExecutor(tasks)
executor.execute()