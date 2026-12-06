from app.services.workflow_executor import WorkflowExecutor

attempts = 0


def unstable_task():
    global attempts
    attempts += 1

    print(f"Attempt number: {attempts}")

    if attempts < 3:
        raise Exception("Temporary failure")

    print("Task succeeded on third attempt!")


tasks = [
    {
        "id": "unstable_task",
        "function": unstable_task,
        "retries": 2
    }
]

executor = WorkflowExecutor(tasks, max_retries=0)
executor.execute()