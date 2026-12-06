from datetime import date

from app.services.backfill import BackfillService


backfill = BackfillService()

try:
    dates = backfill.get_dates(
        date(2026, 12, 5),
        date(2026, 12, 1)
    )

    print(dates)

except ValueError as error:
    print("Backfill Error:", error)