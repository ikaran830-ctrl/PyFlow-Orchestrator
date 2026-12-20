import time


class WorkflowMonitor:

    def __init__(self, tasks):
        self.status = {}
        self.execution_times = {}
        self.start_times = {}
        self.finish_times = {}
        self.workflow_start_time = None

        for task in tasks:
            self.status[task["id"]] = "Pending"
            self.execution_times[task["id"]] = 0

    def update_status(self, task_id, new_status):
        self.status[task_id] = new_status

    def start_task(self, task_id):

        current_time = time.time()

        if self.workflow_start_time is None:
            self.workflow_start_time = current_time

        self.start_times[task_id] = current_time

    def finish_task(self, task_id):

        current_time = time.time()

        start_time = self.start_times.get(task_id)

        if start_time is not None:
            self.finish_times[task_id] = current_time

            elapsed = current_time - start_time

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

    def get_task_timeline(self):

        timeline = []

        for task_id in self.status:

            start_time = self.start_times.get(task_id)
            finish_time = self.finish_times.get(task_id)

            if start_time is None:
                continue

            start_offset = round(
                start_time - self.workflow_start_time, 4
            )

            duration = self.execution_times.get(task_id, 0)

            timeline.append({
                "task_id": task_id,
                "status": self.status[task_id],
                "start_offset": start_offset,
                "duration": duration,
                "start_time": start_time,
                "finish_time": finish_time
            })

        return timeline