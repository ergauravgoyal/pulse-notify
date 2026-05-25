from typing import Any, Dict

from pulse.models import NotificationLog


def create(alert: Any, triggered_price: Any, message: str) -> NotificationLog:
    return NotificationLog.objects.create(
        alert=alert,
        triggered_price=triggered_price,
        message=message,
    )


def count_all() -> Dict[str, int]:
    from django.db.models import Count

    return NotificationLog.objects.aggregate(total_notifications=Count('id'))
