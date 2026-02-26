from config.celery import app

from apps.finance.services import process_refund


@app.task(name="apps.finance.tasks.refund_task")  # type: ignore[untyped-decorator]
def refund_task(refund_id: int) -> None:
    """Process a refund asynchronously via the external refund API."""
    process_refund(refund_id)
