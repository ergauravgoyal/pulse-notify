import json
import random

from django.http import HttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from .services.prices import PriceUnavailableError, RouteNotFoundError, get_current_price, set_stored_price


MOCK_PRICES = {
    'DEL-BOM': (3000, 7000),
    'BLR-HYD': (1500, 4000),
    'DEL-BLR': (4000, 9000),
    'BOM-GOA': (2000, 5000),
}


class FlightPriceView(View):
    def get(self, request):
        route = request.GET.get('route', '')
        try:
            return JsonResponse(get_current_price(route))
        except RouteNotFoundError as exc:
            return JsonResponse({'error': str(exc)}, status=404)
        except PriceUnavailableError as exc:
            return JsonResponse({'error': str(exc)}, status=404)


@method_decorator(csrf_exempt, name='dispatch')
class FlightPriceUpdateView(View):
    def post(self, request):
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        route = payload.get('route', '')
        price = payload.get('price')
        if price is None:
            return JsonResponse({'error': 'price is required'}, status=400)

        try:
            price_data = set_stored_price(route, price)
        except RouteNotFoundError as exc:
            return JsonResponse({'error': str(exc)}, status=404)
        except ValueError as exc:
            return JsonResponse({'error': str(exc)}, status=400)

        return JsonResponse(price_data)


class HealthCheckView(View):
    def get(self, request):
        return HttpResponse('OK')
