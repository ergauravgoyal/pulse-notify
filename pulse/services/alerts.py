from decimal import Decimal

from pulse.repositories import alerts as alert_repository
from pulse.services.prices import build_route, get_current_price


def find_triggered_alerts():
    active_alerts = alert_repository.active_alerts()
    checked = active_alerts.count()
    routes = alert_repository.distinct_active_routes()
    triggered = []

    for origin, destination in routes:
        route = build_route(origin, destination)
        try:
            price_data = get_current_price(route)
            current_price = Decimal(str(price_data['price']))
        except Exception:
            continue

        route_alerts = alert_repository.active_alerts_for_route(origin, destination)
        for alert in route_alerts:
            if current_price <= alert.threshold_price:
                alert_repository.mark_triggered(alert)
                triggered.append((alert.id, current_price))

    return {'checked': checked, 'triggered': triggered}
