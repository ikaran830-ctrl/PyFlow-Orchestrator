from app.services.workflow_loader import WorkflowLoader


loader = WorkflowLoader("../workflows/example.yaml")

workflow = loader.load()

print("Workflow Name:", workflow["name"])
print("\nTasks:")

for task in workflow["tasks"]:
    print(task)