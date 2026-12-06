from app.services.workflow_executor import WorkflowExecutor

from app.services.tasks import (
    extract_data,
    validate_data,
    load_data
)


def fail_transform():
    print("Transforming data...")
    raise Exception("Transformation failed!")


tasks = [
    {
        "id": "extract",
        "function": extract_data
    },
    {
        "id": "transform",
        "depends_on": ["extract"],
        "function": fail_transform
    },
   {
    "id": "validate",
    "depends_on": ["transform"],
    "function": validate_data
},
{
    "id": "load",
    "depends_on": ["validate"],
    "function": load_data
}
]


executor = WorkflowExecutor(tasks)
executor.execute()