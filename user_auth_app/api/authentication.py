from rest_framework_simplejwt.authentication import JWTAuthentication

class CookieJWTAuthentication(JWTAuthentication):
    """Authenticates users via JWT from authorization headers or cookies."""

    def authenticate(self, request):
        """Extracts and validates the JWT from the request header or cookies."""
        header = self.get_header(request)
        raw_token = self.get_raw_token(header) if header else request.COOKIES.get("access_token")
        if raw_token is None:
            return None
        validated_token = self.get_validated_token(raw_token)
        return self.get_user(validated_token), validated_token