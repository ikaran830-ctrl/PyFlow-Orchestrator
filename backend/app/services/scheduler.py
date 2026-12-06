from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler


class WorkflowScheduler:

    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start(self):
        self.scheduler.start()
        print("Workflow Scheduler started")

    def shutdown(self):
        self.scheduler.shutdown()
        print("Workflow Scheduler stopped")

    def add_job(self, function, delay_seconds):
        run_time = datetime.now() + timedelta(seconds=delay_seconds)

        self.scheduler.add_job(
            function,
            "date",
            run_date=run_time
        )

        print(f"Workflow scheduled to run in {delay_seconds} seconds")