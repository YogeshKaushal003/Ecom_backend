from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework import status
from .serializers import *
from rest_framework.permissions import IsAuthenticated

from .serializers import RegisterSerializer
from common.utils import success_response, error_response


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if not serializer.is_valid():
            return error_response(
                message="Validation failed",
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        user = serializer.save()

        return success_response(
            message="User registered successfully",
            data={
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name
            },
            status_code=status.HTTP_201_CREATED
        )


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(
            data=request.data,
            context={"request": request}
        )

        if not serializer.is_valid():
            return error_response(
                message="Login failed",
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data
        user = data["user"]

        return success_response(
            message="Login successful",
            data={
                "access_token": data["access"],
                "refresh_token": data["refresh"],
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "full_name": user.full_name
                }
            }
        )
    
class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        serializer = ProfileSerializer(user)

        return success_response(
            message="Profile fetched successfully",
            data=serializer.data
        )

class RefreshTokenAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)

        if not serializer.is_valid():
            return error_response(
                message="Token refresh failed",
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        return success_response(
            message="Token refreshed successfully",
            data={
                "access_token": serializer.validated_data["access"]
            }
        )