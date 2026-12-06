import time


class WorkflowMonitor:

    def __init__(self, tasks):
        self.status = {}
        self.execution_times = {}
        self.start_times = {}

        for task in tasks:
            self.status[task["id"]] = "Pending"
            self.execution_times[task["id"]] = 0

    def update_status(self, task_id, new_status):
        self.status[task_id] = new_status

    def start_task(self, task_id):
        self.start_times[task_id] = time.time()

    def finish_task(self, task_id):
        start_time = self.start_times.get(task_id)

        if start_time is not None:
            elapsed = time.time() - start_time
            self.execution_times[task_id] = round(elapsed, 4)

    def get_status(self):
        return self.status

    def get_execution_times(self):
        return self.execution_times

    def get_progress(self):
        total_tasks = len(self.status)

        if total_tasks == 0:
            return 0

        completed_tasks = sum(
            1 for status in self.status.values()
            if status in ["Success", "Failed", "Skipped"]
        )

        return (completed_tasks / total_tasks) * 100