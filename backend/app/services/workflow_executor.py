from app.services.dag_engine import DAGEngine
from app.services.monitoring import WorkflowMonitor
from app.services.history import WorkflowHistory
from app.services.alerts import AlertService


class WorkflowExecutor:

    def __init__(self, tasks, max_retries=2, workflow_name="example_workflow"):
        self.tasks = tasks
        self.max_retries = max_retries
        self.workflow_name = workflow_name

        self.monitor = WorkflowMonitor(tasks)
        self.status = self.monitor.status
        self.history = WorkflowHistory()
        self.alert_service = AlertService()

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

            if any(
                self.status[dependency] in ["Failed", "Skipped"]
                for dependency in dependencies
            ):
                self.status[task_id] = "Skipped"
                print(f"Task {task_id} skipped due to dependency failure")
                continue

            self.status[task_id] = "Running"
            self.monitor.start_task(task_id)

            print(f"Running task: {task_id}")

            function = task.get("function")

            if not function:
                print(f"No function assigned to {task_id}")
                self.status[task_id] = "Success"
                self.monitor.finish_task(task_id)
                continue

            retries = task.get("retries", self.max_retries)
            attempt = 0

            while attempt <= retries:

                try:
                    function()

                    self.status[task_id] = "Success"
                    print(f"Task {task_id} completed successfully")
                    break

                except Exception as error:

                    attempt += 1

                    if attempt <= retries:
                        print(
                            f"Task {task_id} failed. "
                            f"Retrying ({attempt}/{retries})..."
                        )
                    else:
                        self.status[task_id] = "Failed"
                        print(
                            f"Task {task_id} failed after "
                            f"{retries} retries: {error}"
                        )

            self.monitor.finish_task(task_id)

            progress = self.monitor.get_progress()
            print(f"Workflow Progress: {progress:.1f}%\n")

        print("\nFinal Task Status:")

        for task_id, status in self.status.items():
            print(f"{task_id}: {status}")

        print(
            f"\nFinal Workflow Progress: "
            f"{self.monitor.get_progress():.1f}%"
        )

        print("\nTask Execution Times:")

        for task_id, duration in self.monitor.get_execution_times().items():
            print(f"{task_id}: {duration} seconds")

        self.history.save_execution(
            self.workflow_name,
            self.status,
            self.monitor.get_execution_times()
        )
        workflow_status = (
            "Failed"
            if "Failed" in self.status.values()
            else "Success"
        )

        self.alert_service.send_alert(
            self.workflow_name,
            workflow_status
        )
