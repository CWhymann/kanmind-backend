from rest_framework import serializers
from auth_app.models import User


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for creating a new user with password confirmation."""
    password = serializers.CharField(write_only=True)
    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["fullname", "email", "password", "repeated_password"]

    def validate(self, attrs):
        """Ensure the passwords match."""
        if attrs["password"] != attrs["repeated_password"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        """Create and return the new user instance."""
        validated_data.pop("repeated_password")
        return User.objects.create_user(**validated_data)