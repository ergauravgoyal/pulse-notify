from rest_framework.permissions import BasePermission
from .models import UserProfile


class IsAdminUser(BasePermission):
    """Allow access only to users whose UserProfile.role == ADMIN."""

    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return False
        profile = getattr(user, 'profile', None)
        if not profile:
            return False
        return profile.role == UserProfile.Role.ADMIN
