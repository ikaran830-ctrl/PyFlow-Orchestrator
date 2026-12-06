from datetime import date, timedelta


class BackfillService:

    def get_dates(self, start_date: date, end_date: date):

        if start_date > end_date:
            raise ValueError("Start date cannot be after end date.")

        dates = []
        current_date = start_date

        while current_date <= end_date:
            dates.append(current_date)
            current_date += timedelta(days=1)

        return dates
    def run_backfill(self, start_date, end_date, tasks):

        dates = self.get_dates(start_date, end_date)

        successful_runs = 0
        failed_runs = 0

        for current_date in dates:

            print(f"\nRunning backfill for date: {current_date}")

            try:
                from app.services.workflow_executor import WorkflowExecutor

                executor = WorkflowExecutor(
                    tasks,
                    workflow_name=f"example_workflow_{current_date}"
                )

                executor.execute()

                if "Failed" in executor.status.values():
                    failed_runs += 1
                else:
                    successful_runs += 1

            except Exception as error:

                failed_runs += 1

                print(
                    f"Backfill failed for {current_date}: {error}"
                )

        return {
            "total_runs": len(dates),
            "successful_runs": successful_runs,
            "failed_runs": failed_runs
        }