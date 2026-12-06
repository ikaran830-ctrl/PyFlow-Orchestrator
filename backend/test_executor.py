from app.services.dag_engine import DAGEngine


class WorkflowExecutor:

    def __init__(self, tasks):
        self.tasks = tasks
        self.status = {}

        for task in tasks:
            self.status[task["id"]] = "Pending"

    def execute(self):

        engine = DAGEngine(self.tasks)
        execution_order = engine.topological_sort()

        print("\nStarting Workflow Execution...\n")

        for task_id in execution_order:

            task = next(
                task for task in self.tasks
                if task["id"] == task_id
            )

            dependencies = task.get("depends_on", [])

            # Check whether dependencies have failed or been skipped
            if any(
                self.status[dependency] in ["Failed", "Skipped"]
                for dependency in dependencies
            ):
                self.status[task_id] = "Skipped"
                print(f"Task {task_id} skipped due to dependency failure")
                continue

            self.status[task_id] = "Running"
            print(f"Running task: {task_id}")

            try:
                function = task.get("function")

                if function:
                    function()

                self.status[task_id] = "Success"
                print(f"Task {task_id} completed successfully")

            except Exception as error:
                self.status[task_id] = "Failed"
                print(f"Task {task_id} failed: {error}")

        print("\nFinal Task Status:")

        for task_id, status in self.status.items():
            print(f"{task_id}: {status}")