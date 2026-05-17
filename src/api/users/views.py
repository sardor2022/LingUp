import logging
from django.core.cache import cache
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from src.apps.users.models import Code, Users, UserImage
from src.apps.common.permissions import IsOwnerOrReadOnly
from src.apps.users.models import UserTelegramData, VisitTimer

from src.apps.notification.models import Notification
from src.apps.notification.utils import send_ws_notification
from src.apps.users.task import send_html_email_task
from .serializers import (
    UserTelegramDataSerializer, TimerSerializer, ConfirmSerializer, RegisterSerializer, UsersSerializer,
    ForgotPasswordSerializer, RestorePasswordSerializer, LogoutSerializer, UserImageSerializer, UserProfileSerializer,
)
from ...apps.users.utils import get_client_ip

logger = logging.getLogger(__name__)


@extend_schema(tags=["Auth"])
class CustomLoginView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        logger.info(f"Login attempt: email={request.data.get('email', 'unknown')}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.user
        refresh = RefreshToken.for_user(user)
        access_token_obj = refresh.access_token
        access_jti = access_token_obj["jti"]

        cache.set(
            f"user_token_{user.id}",
            access_jti,
            timeout=int(access_token_obj.lifetime.total_seconds()),
        )

        msg = f"Welcome back, {user.first_name or user.email}!"
        Notification.objects.create(user=user, message=msg)
        send_ws_notification(user.id, msg)

        logger.info(f"Login successful: user_id={user.id}")
        return Response(
            {"refresh": str(refresh), "access": str(access_token_obj)},
            status=status.HTTP_200_OK,
        )


@extend_schema(tags=["Auth"])
class RegisterViewSet(viewsets.GenericViewSet):
    queryset = Users.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request):
        logger.info(f"Registration attempt: email={request.data.get('email')}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_html_email_task(to=user.email, user_id=user.id)

        logger.info(f"Registration successful: user_id={user.id}")
        return Response(
            {"message": "We sent a confirmation code to your email."},
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=["Auth"])
class ConfirmViewSet(viewsets.GenericViewSet):
    serializer_class = ConfirmSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        logger.info(f"Account confirmation attempt: code={request.data.get('code')}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code_obj = Code.objects.select_related("user").get(
            code=serializer.validated_data["code"]
        )
        user = code_obj.user
        user.is_active = True
        user.save(update_fields=["is_active"])
        code_obj.delete()

        logger.info(f"Account confirmed: user_id={user.id}")
        return Response(
            {"message": "Confirmed Successfully."}, status=status.HTTP_200_OK
        )


@extend_schema(tags=["Auth"])
class UsersListViewSet(viewsets.GenericViewSet):
    serializer_class = UsersSerializer
    queryset = Users.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def list(self, request):
        logger.info(f"User list requested by user_id={request.user.id}")
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Auth"])
class ForgotPasswordViewSet(viewsets.GenericViewSet):
    serializer_class = ForgotPasswordSerializer
    queryset = Users.objects.all()

    def create(self, request):
        logger.info(f"Forgot password request: email={request.data.get('email')}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        user = Users.objects.get(email=email)
        send_html_email_task(email, user.id)

        logger.info(f"Password reset code sent: user_id={user.id}")
        return Response({"message": "We Sent Code to Your Email"})


@extend_schema(tags=["Auth"])
class RestorePasswordViewSet(viewsets.GenericViewSet):
    serializer_class = RestorePasswordSerializer
    queryset = Users.objects.all()

    def create(self, request):
        code = request.query_params.get("code")
        logger.info(f"Password restore attempt: code={code}")

        if not code:
            logger.warning("Password restore failed: missing code param")
            return Response({"error": "Code is required in query params."}, status=400)
        code_obj = Code.objects.get(code=code)
        if not code_obj:
            logger.warning(f"Password restore failed: invalid code {code}")
            return Response({"error": "Invalid code."}, status=404)

        if code_obj.expired_time < timezone.now():
            logger.warning(f"Password restore failed: expired code {code}")
            return Response({"error": "Code has expired."}, status=400)

        user = code_obj.user
        serializer = self.get_serializer(data=request.data, context={"user": user})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        logger.info(f"Password updated successfully: user_id={user.id}")
        return Response({"message": "Your password updated successfully"})


@extend_schema(tags=["Auth"])
class LogoutViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    @action(detail=False, methods=["delete"], url_path="logout")
    def logout(self, request):
        logger.info(f"Logout attempt: user_id={request.user.id}")
        tokens = OutstandingToken.objects.filter(user=request.user)
        for token in tokens:
            if not token:
                BlacklistedToken.objects.get_or_create(token=token)
                return None

        cache.delete(f"user_token_{request.user.id}")

        logger.info(f"Logout successful: user_id={request.user.id}")
        return Response({"message": "Logged out successfully."}, status=200)


@extend_schema(tags=["Auth"])
class UserTelegramDataViewSet(viewsets.GenericViewSet):
    serializer_class = UserTelegramDataSerializer
    queryset = UserTelegramData.objects.all()

    def list(self, request):
        logger.info(f"Telegram data list requested by user_id={request.user.id}")
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def create(self, request):
        logger.info(f"Telegram data create request: {request.data}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save()
        logger.info(f"Telegram data saved: id={obj.id}")
        return Response({"message": "User Telegram data saved successfully"})

    @action(methods=["get"], detail=False, url_path="one_user_data")
    def one_user_data(self, request):
        tg_id = request.query_params.get("tg_id")
        logger.info(f"Telegram single user data request: tg_id={tg_id}")

        if not tg_id:
            logger.warning("Telegram data request failed: missing tg_id param")
            return Response(
                {"error": "Need to add to the param telegram id"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = UserTelegramData.objects.get(tg_id=tg_id)
        if not user:
            logger.warning(
                f"Telegram data request failed: user not found tg_id={tg_id}"
            )
            return Response(
                {"error": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserTelegramDataSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(tags=["Auth"])
class UserImageViewSet(viewsets.GenericViewSet):
    serializer_class = UserImageSerializer
    queryset = UserImage.objects.all()
    permission_classes = [IsOwnerOrReadOnly]

    def create(self, request):
        logger.info(f"Image upload attempt by user_id={request.user.id}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save()
        logger.info(f"Image saved: id={obj.id} by user_id={request.user.id}")
        return Response({"message": "Image Saved Successfully"})

    def list(self, request):
        logger.info(f"Image list requested by user_id={request.user.id}")
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Timer"])
class TimerViewSet(viewsets.GenericViewSet):
    queryset = VisitTimer.objects.all()
    serializer_class = TimerSerializer

    @action(methods=['get'], detail=False, url_path='timers')
    def timers(self, request):
        ip = get_client_ip(request)
        now = timezone.now()

        visit, created = VisitTimer.objects.get_or_create(
            ip_address=ip,
            defaults={"start_time": now}
        )

        serializer = self.get_serializer(visit)

        return Response(serializer.data)

    def list(self, request):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

@extend_schema(tags=["Users"])
class UserProfileViewSet(viewsets.GenericViewSet):
    serializer_class = UserProfileSerializer
    queryset = Users.objects.all()
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"], url_path="user-profile")
    def user_profile(self, request):
        profile = Users.objects.get(id=request.user.id)
        serializer = self.get_serializer(profile)
        return Response(serializer.data)