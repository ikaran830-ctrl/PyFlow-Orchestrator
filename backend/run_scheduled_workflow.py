import time

from app.services.workflow_loader import WorkflowLoader
from app.services.workflow_executor import WorkflowExecutor
from app.services.scheduler import WorkflowScheduler

from app.services.tasks import (
    extract_data,
    transform_data,
    validate_data,
    load_data
)


def run_workflow():

    functions = {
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
            task["function"] = functions[function_name]

    print(f"\nWorkflow: {workflow['name']}")

    executor = WorkflowExecutor(tasks)
    executor.execute()


scheduler = WorkflowScheduler()

scheduler.start()

scheduler.add_job(run_workflow, 5)

print("Waiting for scheduled workflow...")

time.sleep(10)

scheduler.shutdown()