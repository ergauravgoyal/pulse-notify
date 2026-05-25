from typing import Optional
from django.contrib.auth import get_user_model


User = get_user_model()


def exists(username: str) -> bool:
    return User.objects.filter(username=username).exists()


def create_user(username: str, password: str, email: Optional[str] = None) -> User:
    return User.objects.create_user(username=username, password=password, email=email)


def get_by_username(username: str) -> Optional[User]:
    try:
        return User.objects.get(username=username)
    except User.DoesNotExist:
        return None
