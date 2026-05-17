from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserSession


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    UserSession.objects.update_or_create(
        user=user, defaults={"token_jti": str(refresh["jti"])}
    )

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')
