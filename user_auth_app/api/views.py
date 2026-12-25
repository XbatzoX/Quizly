from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from .serializers import RegisterSerializer, CustomTokenObtainPairSerializer

class RegisterView(APIView):
    """Handles HTTP POST requests for new user registration."""

    permission_classes = [AllowAny]

    def post(self, request):
        """Validates registration data and creates a new user account."""
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "User created successfully!"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

def set_auth_cookies(response, access_token, refresh_token):
    """Sets HTTP-only access and refresh token cookies on the response."""
    cookie_opts = {"httponly": True, "secure": not settings.DEBUG, "samesite": "Lax"}
    response.set_cookie(key="access_token", value=access_token, **cookie_opts)
    response.set_cookie(key="refresh_token", value=refresh_token, **cookie_opts)

class CookieTokenObtainPairView(TokenObtainPairView):
    """Handles user login and stores JWT tokens in HTTP-only cookies."""

    permission_classes = [AllowAny]
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        """Authenticates the user and attaches JWT cookies to the response."""
        response = super().post(request, *args, **kwargs)
        access = response.data.pop("access", None)
        refresh = response.data.pop("refresh", None)
        set_auth_cookies(response, access, refresh)
        return response

def blacklist_refresh_token(refresh_token):
    """Invalidates the given refresh token by adding it to the blacklist."""
    if not refresh_token:
        return
    try:
        RefreshToken(refresh_token).blacklist()
    except TokenError:
        pass

def clear_auth_cookies(response):
    """Deletes the access and refresh token cookies from the response."""
    response.delete_cookie("access_token", samesite="Lax")
    response.delete_cookie("refresh_token", samesite="Lax")

class LogoutView(APIView):
    """Handles user logout by blacklisting tokens and clearing auth cookies."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Blacklists the refresh token, clears cookies, and returns a logout confirmation."""
        blacklist_refresh_token(request.COOKIES.get("refresh_token"))
        msg = "Log-Out successfully! All Tokens will be deleted. Refresh token is now invalid."
        response = Response({"detail": msg}, status=status.HTTP_200_OK)
        clear_auth_cookies(response)
        return response

def set_single_cookie(response, key, value):
    """Sets a single HTTP-only cookie on the response object."""
    cookie_opts = {"httponly": True, "secure": not settings.DEBUG, "samesite": "Lax"}
    response.set_cookie(key=key, value=value, **cookie_opts)

class CookieTokenRefreshView(TokenRefreshView):
    """Refreshes JWT access tokens using the refresh token stored in cookies."""

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """Extracts the refresh token from cookies and returns a refreshed token response."""
        refresh_token = request.COOKIES.get("refresh_token")
        if not refresh_token:
            return Response({"detail": "Refresh token missing."}, status=status.HTTP_401_UNAUTHORIZED)
        return self.build_refresh_response(refresh_token)

    def build_refresh_response(self, refresh_token):
        """Validates the refresh token and sets updated JWT cookies on the response."""
        serializer = self.get_serializer(data={"refresh": refresh_token})
        try:
            serializer.is_valid(raise_exception=True)
        except (TokenError, InvalidToken):
            return Response({"detail": "Refresh token invalid."}, status=status.HTTP_401_UNAUTHORIZED)
        response = Response({"detail": "Token refreshed"}, status=status.HTTP_200_OK)
        set_single_cookie(response, "access_token", serializer.validated_data["access"])
        if "refresh" in serializer.validated_data:
            set_single_cookie(response, "refresh_token", serializer.validated_data["refresh"])
        return response