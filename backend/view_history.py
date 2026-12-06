from app.services.history import WorkflowHistory


history_manager = WorkflowHistory()

history = history_manager.get_history()

if not history:
    print("No workflow execution history found.")

else:
    print("\n========== WORKFLOW EXECUTION HISTORY ==========\n")

    for index, record in enumerate(history, start=1):

        print(f"Execution #{index}")
        print(f"Workflow Name: {record['workflow_name']}")
        print(f"Execution Date: {record['execution_date']}")
        print(f"Overall Status: {record['status']}")

        print("\nTask Status:")

        for task_id, status in record["task_status"].items():
            print(f"  {task_id}: {status}")

        print("\nExecution Times:")

        for task_id, duration in record["execution_times"].items():
            print(f"  {task_id}: {duration} seconds")

        print("\n" + "-" * 50)