from app.services.dag_engine import DAGEngine


tasks = [
    {
        "id": "extract"
    },
    {
        "id": "transform",
        "depends_on": ["extract"]
    },
    {
        "id": "validate",
        "depends_on": ["extract"]
    },
    {
        "id": "load",
        "depends_on": ["transform", "validate"]
    }
]

engine = DAGEngine(tasks)

print("Workflow Execution Order:")
print(engine.topological_sort())
print("\nTesting Circular Dependency:")

cyclic_tasks = [
    {"id": "task_a", "depends_on": ["task_b"]},
    {"id": "task_b", "depends_on": ["task_a"]}
]

try:
    engine = DAGEngine(cyclic_tasks)
    print(engine.topological_sort())
except ValueError as error:
    print("Error detected:", error)