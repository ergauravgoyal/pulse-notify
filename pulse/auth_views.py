from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from pulse.repositories import users as user_repository


def get_access_token_for_user(user):
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email')
        if not username or not password:
            return Response({'detail': 'username and password required'}, status=status.HTTP_400_BAD_REQUEST)
        if user_repository.exists(username):
            return Response({'detail': 'username already exists'}, status=status.HTTP_400_BAD_REQUEST)
        user = user_repository.create_user(username=username, password=password, email=email)
        # profile auto-created by signal
        token = get_access_token_for_user(user)
        role = getattr(user.profile, 'role', None)
        return Response({'username': user.username, 'access': token, 'role': role}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        token = get_access_token_for_user(user)
        role = getattr(user.profile, 'role', None)
        return Response({'username': user.username, 'access': token, 'role': role})
