from decimal import Decimal

from django.db import transaction

from pulse.repositories import alerts as alert_repository
from pulse.repositories import notifications as notification_repository


def create_notification(alert_id, triggered_price):
    with transaction.atomic():
        alert = alert_repository.get_for_update(alert_id)
        message = (
            f'Price alert triggered! {alert.origin}-{alert.destination} is now Rs. '
            f'{triggered_price} - below your threshold of Rs. {alert.threshold_price}'
        )
        log = notification_repository.create(alert, Decimal(str(triggered_price)), message)

    return log
