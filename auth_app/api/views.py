from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.models import User
from .serializers import RegisterSerializer


def get_auth_response(user):
    """Generate the standard authentication response including token and user details."""
    token, _ = Token.objects.get_or_create(user=user)
    return {
        "token": token.key,
        "fullname": user.fullname,
        "email": user.email,
        "user_id": user.id,
    }


class RegisterView(APIView):
    """View for registering a new user."""
    permission_classes = [AllowAny]

    def post(self, request):
        """Create a new user and return an authentication token."""
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                get_auth_response(user), status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """View for authenticating a user and returning a token."""
    permission_classes = [AllowAny]

    def post(self, request):
        """Authenticate the user using email and password."""
        email = request.data.get("email")
        password = request.data.get("password")
        
        user = authenticate(request, username=email, password=password)

        if user is not None:
            return Response(
                get_auth_response(user), status=status.HTTP_200_OK
            )
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_400_BAD_REQUEST,
        )


class EmailCheckView(APIView):
    """View to check if an email address exists in the system."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Retrieve user details based on the provided email query parameter."""
        email = request.query_params.get("email")
        if not email:
            return Response(
                {"error": "Email parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(email=email).first()
        
        if user is not None:
            return Response(
                {
                    "id": user.id,
                    "email": user.email,
                    "fullname": user.fullname,
                }, 
                status=status.HTTP_200_OK
            )
            
        return Response(
            {"error": "Email not found."},
            status=status.HTTP_404_NOT_FOUND,
        )