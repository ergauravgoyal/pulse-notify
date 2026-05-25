from django.db.models import Count, Q
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import NotificationLog, PriceAlert
from .permissions import IsAdminUser


class AdminSummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        alert_counts = PriceAlert.objects.aggregate(
            total_alerts=Count('id'),
            active_alerts=Count('id', filter=Q(status=PriceAlert.Status.ACTIVE)),
            triggered_alerts=Count('id', filter=Q(status=PriceAlert.Status.TRIGGERED)),
        )
        notification_counts = NotificationLog.objects.aggregate(total_notifications=Count('id'))
        top_routes = (
            PriceAlert.objects.values('origin', 'destination')
            .annotate(alert_count=Count('id'))
            .order_by('-alert_count', 'origin', 'destination')[:5]
        )

        return Response({
            'total_alerts': alert_counts.get('total_alerts'),
            'active_alerts': alert_counts.get('active_alerts'),
            'triggered_alerts': alert_counts.get('triggered_alerts'),
            'total_notifications': notification_counts.get('total_notifications'),
            'top_routes': [
                {
                    'route': f"{route['origin']}-{route['destination']}",
                    'alert_count': route['alert_count'],
                }
                for route in top_routes
            ],
        })
