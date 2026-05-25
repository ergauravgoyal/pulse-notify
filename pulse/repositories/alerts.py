from typing import Any, Dict, List, Optional
from django.db.models.query import QuerySet

from pulse.models import PriceAlert


def active_alerts() -> QuerySet:
    return PriceAlert.objects.filter(status=PriceAlert.Status.ACTIVE)


def route_exists(origin: str, destination: str) -> bool:
    return PriceAlert.objects.filter(origin=origin, destination=destination).exists()


def distinct_active_routes() -> QuerySet:
    return active_alerts().values_list('origin', 'destination').distinct()


def active_alerts_for_route(origin: str, destination: str) -> QuerySet:
    return active_alerts().filter(origin=origin, destination=destination)


def mark_triggered(alert: PriceAlert) -> PriceAlert:
    alert.status = PriceAlert.Status.TRIGGERED
    alert.save(update_fields=['status'])
    return alert


def get_for_update(alert_id: int) -> PriceAlert:
    return PriceAlert.objects.select_for_update().get(id=alert_id)


def count_summary() -> Dict[str, int]:
    from django.db.models import Count, Q

    qs = PriceAlert.objects.aggregate(
        total_alerts=Count('id'),
        active_alerts=Count('id', filter=Q(status=PriceAlert.Status.ACTIVE)),
        triggered_alerts=Count('id', filter=Q(status=PriceAlert.Status.TRIGGERED)),
    )
    return qs


def top_routes(limit: int = 5) -> List[Dict[str, int]]:
    from django.db.models import Count

    top_qs = (
        PriceAlert.objects.values('origin', 'destination')
        .annotate(alert_count=Count('id'))
        .order_by('-alert_count')[:limit]
    )
    return [{'route': f"{r['origin']}-{r['destination']}", 'alert_count': r['alert_count']} for r in top_qs]


def list_by_user(user: Any) -> QuerySet:
    return PriceAlert.objects.filter(user=user)


def mark_inactive(alert: PriceAlert) -> PriceAlert:
    alert.status = PriceAlert.Status.INACTIVE
    alert.save(update_fields=['status'])
    return alert


def count_by_user(user: Any) -> Dict[str, int]:
    from django.db.models import Count, Q

    return PriceAlert.objects.filter(user=user).aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(status=PriceAlert.Status.ACTIVE)),
        triggered=Count('id', filter=Q(status=PriceAlert.Status.TRIGGERED)),
    )


def for_status(user: Any, status: str) -> QuerySet:
    return PriceAlert.objects.filter(user=user, status=status)


def to_notify(minutes: Optional[int] = None) -> QuerySet:
    """
    Return alerts eligible for notification.

    - If `minutes` is None: returns active alerts with no notifications yet.
    - If `minutes` is provided: returns active alerts whose last notification
      was older than `minutes` minutes, or which have never been notified.
    """
    from django.db.models import Max, Q
    from django.utils import timezone
    from datetime import timedelta

    qs = active_alerts()
    if minutes is None:
        return qs.filter(notifications__isnull=True)

    cutoff = timezone.now() - timedelta(minutes=minutes)
    return qs.annotate(last_notified=Max('notifications__notified_at')).filter(
        Q(last_notified__lt=cutoff) | Q(last_notified__isnull=True)
    )


def bulk_mark_triggered(alert_ids: List[int]) -> int:
    """Efficiently mark multiple alerts as triggered. Returns number of rows updated."""
    return PriceAlert.objects.filter(id__in=alert_ids).update(status=PriceAlert.Status.TRIGGERED)
