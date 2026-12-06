from app.services.monitoring import WorkflowMonitor

tasks = [
    {"id": "extract"},
    {"id": "transform"},
    {"id": "validate"},
    {"id": "load"}
]

monitor = WorkflowMonitor(tasks)

print("Initial Status:")
print(monitor.get_status())

print("\nInitial Progress:")
print(f"{monitor.get_progress()}%")

monitor.update_status("extract", "Success")
monitor.update_status("transform", "Success")

print("\nUpdated Status:")
print(monitor.get_status())

print("\nUpdated Progress:")
print(f"{monitor.get_progress()}%")