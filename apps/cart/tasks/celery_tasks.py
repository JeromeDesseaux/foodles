from config.celery import app

from apps.cart.services import release_expired_carts as _release_expired_carts


@app.task(name="apps.cart.tasks.release_expired_carts")  # type: ignore[untyped-decorator]
def release_expired_carts() -> None:
    """Release stock items from expired carts."""
    _release_expired_carts()
