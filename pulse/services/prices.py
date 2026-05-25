import random
from decimal import Decimal
from typing import Dict, Optional, Tuple

import redis
from django.conf import settings

from pulse.repositories import alerts as alert_repository


MOCK_PRICES = {
    'DEL-BOM': (3000, 7000),
    'BLR-HYD': (1500, 4000),
    'DEL-BLR': (4000, 9000),
    'BOM-GOA': (2000, 5000),
    'DEL-JAI': (2000, 4000),
    'JAI-BLR': (5000, 8000),
}


class RouteNotFoundError(ValueError):
    pass


class PriceUnavailableError(ValueError):
    pass


def build_route(origin: str, destination: str) -> str:
    return f'{origin}-{destination}'


def parse_route(route: str) -> Tuple[str, str]:
    try:
        origin, destination = route.split('-', 1)
    except ValueError as exc:
        raise RouteNotFoundError('Route not found') from exc

    if not origin or not destination:
        raise RouteNotFoundError('Route not found')

    return origin, destination


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)


def route_exists(route: str) -> bool:
    if route in MOCK_PRICES:
        return True

    origin, destination = parse_route(route)
    return alert_repository.route_exists(origin, destination)


def get_stored_price(route: str) -> Optional[Decimal]:
    price = get_redis_client().get(f'flight-price:{route}')
    if price is None:
        return None
    return Decimal(str(price))


def set_stored_price(route: str, price: int) -> Dict[str, object]:
    if not route_exists(route):
        raise RouteNotFoundError('Route not found')

    try:
        price = int(price)
    except (TypeError, ValueError) as exc:
        raise ValueError('price must be an integer') from exc

    get_redis_client().set(f'flight-price:{route}', price)
    return {'route': route, 'price': price, 'source': 'redis'}


def get_current_price(route: str) -> Dict[str, object]:
    if not route_exists(route):
        raise RouteNotFoundError('Route not found')

    stored_price = get_stored_price(route)
    if stored_price is not None:
        return {'route': route, 'price': int(stored_price), 'source': 'redis'}

    price_range = MOCK_PRICES.get(route)
    if not price_range:
        raise PriceUnavailableError('No price available for route')

    return {'route': route, 'price': random.randint(*price_range), 'source': 'mock'}
