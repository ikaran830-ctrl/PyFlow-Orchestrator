import time
from datetime import datetime, timezone
from threading import Event, Lock
from concurrent.futures import ThreadPoolExecutor, as_completed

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

        self.pause_event = Event()
        self.pause_event.set()

        # Real-time log storage
        self.logs = []
        self.log_lock = Lock()

    def add_log(self, event, message, task_id=None):

        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "task_id": task_id,
            "message": message
        }

        with self.log_lock:
            self.logs.append(log_entry)

        print(message)

    def get_logs(self):
        with self.log_lock:
            return list(self.logs)

    def pause(self):
        self.pause_event.clear()
        self.add_log("Paused", "Workflow paused.")

    def resume(self):
        self.pause_event.set()
        self.add_log("Resumed", "Workflow resumed.")

    def execute_task(self, task):

        task_id = task["id"]
        function = task.get("function")

        retries = task.get("retries", self.max_retries)
        attempt = 0

        self.status[task_id] = "Running"
        self.monitor.start_task(task_id)

        self.add_log(
            "Started",
            f"Task {task_id} started.",
            task_id
        )

        if not function:
            self.status[task_id] = "Success"
            self.monitor.finish_task(task_id)

            self.add_log(
                "Success",
                f"Task {task_id} completed successfully.",
                task_id
            )
            return

        while attempt <= retries:

            try:
                if attempt > 0:
                    self.add_log(
                        "Retry",
                        f"Task {task_id}: attempt {attempt + 1}.",
                        task_id
                    )

                function()

                self.status[task_id] = "Success"

                self.add_log(
                    "Success",
                    f"Task {task_id} completed successfully.",
                    task_id
                )
                break

            except Exception as error:

                attempt += 1

                if attempt <= retries:

                    delay = 2 ** (attempt - 1)

                    self.add_log(
                        "Retry",
                        f"Task {task_id} failed. "
                        f"Retrying ({attempt}/{retries}) "
                        f"after {delay} seconds. Error: {error}",
                        task_id
                    )

                    time.sleep(delay)

                else:
                    self.status[task_id] = "Failed"

                    self.add_log(
                        "Failed",
                        f"Task {task_id} failed after "
                        f"{retries} retries: {error}",
                        task_id
                    )

        self.monitor.finish_task(task_id)

    def execute(self):

        engine = DAGEngine(self.tasks)
        engine.validate()

        self.add_log(
            "Workflow Started",
            f"Workflow {self.workflow_name} started."
        )

        remaining_tasks = {
            task["id"]: task for task in self.tasks
        }

        with ThreadPoolExecutor(max_workers=len(self.tasks) or 1) as executor:

            while remaining_tasks:

                self.pause_event.wait()

                ready_tasks = []

                for task_id, task in list(remaining_tasks.items()):

                    dependencies = task.get("depends_on", [])

                    if any(
                        self.status[dependency] in ["Failed", "Skipped"]
                        for dependency in dependencies
                    ):
                        self.status[task_id] = "Skipped"

                        self.add_log(
                            "Skipped",
                            f"Task {task_id} skipped due to dependency failure.",
                            task_id
                        )

                        del remaining_tasks[task_id]

                    elif all(
                        self.status[dependency] == "Success"
                        for dependency in dependencies
                    ):
                        ready_tasks.append(task)
                        del remaining_tasks[task_id]

                if not ready_tasks:

                    if remaining_tasks:
                        raise RuntimeError(
                            "Workflow cannot make progress"
                        )

                    break

                futures = [
                    executor.submit(self.execute_task, task)
                    for task in ready_tasks
                ]

                for future in as_completed(futures):
                    future.result()

        self.add_log(
            "Workflow Finished",
            f"Workflow {self.workflow_name} execution finished."
        )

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