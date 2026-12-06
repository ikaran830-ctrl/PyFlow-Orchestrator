import json
from datetime import datetime
from pathlib import Path


class WorkflowHistory:

    def __init__(self):
        self.file_path = (
            Path(__file__).resolve().parents[2]
            / "workflow_history.json"
        )

    def save_execution(self, workflow_name, task_status, execution_times):

        history = self.get_history()

        overall_status = (
            "Failed"
            if "Failed" in task_status.values()
            else "Success"
        )

        record = {
            "workflow_name": workflow_name,
            "execution_date": datetime.now().isoformat(),
            "status": overall_status,
            "task_status": task_status,
            "execution_times": execution_times
        }

        history.append(record)

        with open(self.file_path, "w") as file:
            json.dump(history, file, indent=4)

        print("Workflow execution history saved successfully!")

    def get_history(self):

        if not self.file_path.exists():
            return []

        with open(self.file_path, "r") as file:
            return json.load(file)