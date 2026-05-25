from django.urls import path, include
from .views import FlightPriceUpdateView, FlightPriceView, HealthCheckView
from rest_framework.routers import DefaultRouter
from .api import PriceAlertViewSet
from .admin_api import AdminSummaryView
from .auth_views import RegisterView, LoginView

router = DefaultRouter()
router.register(r'alerts', PriceAlertViewSet, basename='alert')

urlpatterns = [
    path('flights/price/', FlightPriceView.as_view(), name='flight-price'),
    path('flights/price/update/', FlightPriceUpdateView.as_view(), name='flight-price-update'),
    path('health/', HealthCheckView.as_view(), name='health'),
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/login/', LoginView.as_view(), name='auth-login'),
    path('', include(router.urls)),
    path('admin/summary/', AdminSummaryView.as_view(), name='admin-summary'),
]
