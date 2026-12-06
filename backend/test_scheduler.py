import time

from app.services.scheduler import WorkflowScheduler


def test_workflow():
    print("Workflow executed successfully!")


scheduler = WorkflowScheduler()

scheduler.start()

scheduler.add_job(test_workflow, 5)

print("Waiting for scheduled workflow...")

time.sleep(8)

scheduler.shutdown()