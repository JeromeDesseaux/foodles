import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("foodles")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks(["apps.cart.tasks", "apps.finance.tasks"])

app.conf.beat_schedule = {
    "release-expired-carts": {
        "task": "apps.cart.tasks.release_expired_carts",
        "schedule": crontab(minute="*/1"),
    },
}
