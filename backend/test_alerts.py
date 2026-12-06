from app.services.alerts import AlertService


alert = AlertService()

print("Testing successful workflow:")
print(alert.send_alert("example_workflow", "Success"))

print("\nTesting failed workflow:")
print(alert.send_alert("example_workflow", "Failed"))