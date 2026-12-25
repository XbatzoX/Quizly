from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for validating and creating new user accounts."""

    confirmed_password = serializers.CharField(write_only=True)
    email = serializers.EmailField(
        required = True,
        validators = [UniqueValidator(queryset=User.objects.all())],
    )

    class Meta:
        model = User
        fields = ["username", "email", "password", "confirmed_password"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, attrs):
        """Checks that the password and confirmed_password fields match."""
        if attrs["password"] != attrs["confirmed_password"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        """Creates and returns a new user instance with a hashed password."""
        validated_data.pop("confirmed_password")
        return User.objects.create_user(**validated_data)

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Customizes JWT token responses with login confirmation and user details."""

    def validate(self, attrs):
        """Validates credentials and appends user info and a success message to the token data."""
        data = super().validate(attrs)
        data["detail"] = "Login successfully!"
        data["user"] = {
            "id": self.user.id,
            "username": self.user.username,
            "email": self.user.email,
        }
        return data