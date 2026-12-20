from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import RegisterSerializer, CustomTokenObtainPairSerializer

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "User created successfully!"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

def set_auth_cookies(response, access_token, refresh_token):
    cookie_opts = {"httponly": True, "secure": not settings.DEBUG, "samesite": "Lax"}
    response.set_cookie(key="access_token", value=access_token, **cookie_opts)
    response.set_cookie(key="refresh_token", value=refresh_token, **cookie_opts)

class CookieTokenObtainPairView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        access = response.data.pop("access", None)
        refresh = response.data.pop("refresh", None)
        set_auth_cookies(response, access, refresh)
        return response