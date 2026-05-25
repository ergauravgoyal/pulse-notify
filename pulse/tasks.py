from decimal import Decimal

import requests
from celery import shared_task
from django.conf import settings

from .models import NotificationLog, PriceAlert


@shared_task
def check_prices():
    active_alerts = PriceAlert.objects.filter(status=PriceAlert.Status.ACTIVE)
    routes = active_alerts.values_list('origin', 'destination').distinct()

    for origin, destination in routes:
        route = f'{origin}-{destination}'
        response = requests.get(settings.MOCK_PRICE_URL, params={'route': route}, timeout=10)
        if response.status_code != 200:
            continue

        current_price = response.json().get('price')
        if current_price is None:
            continue

        route_alerts = active_alerts.filter(origin=origin, destination=destination)
        for alert in route_alerts:
            if Decimal(str(current_price)) <= alert.threshold_price:
                send_notification.delay(alert.id, current_price)


@shared_task
def send_notification(alert_id, triggered_price):
    try:
        alert = PriceAlert.objects.get(id=alert_id)
    except PriceAlert.DoesNotExist:
        return {'error': 'alert not found'}

    message = (
        f'Price alert triggered! {alert.origin}-{alert.destination} is now ₹{triggered_price} '
        f'below your threshold of ₹{alert.threshold_price}'
    )
    log = NotificationLog.objects.create(
        alert=alert,
        triggered_price=triggered_price,
        message=message,
    )
    alert.status = PriceAlert.Status.TRIGGERED
    alert.save(update_fields=['status'])
    return {'alert_id': alert_id, 'triggered_price': triggered_price, 'log_id': log.id}
