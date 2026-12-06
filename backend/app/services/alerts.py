class AlertService:

    def send_alert(self, workflow_name, status):

        if status == "Failed":
            message = (
                f"ALERT: Workflow '{workflow_name}' failed."
            )

            print(message)

            return {
                "alert_sent": True,
                "message": message
            }

        message = "No alert required."
        print(message)

        return {
            "alert_sent": False,
            "message": message
        }