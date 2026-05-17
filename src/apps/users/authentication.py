from django.core.cache import cache
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed


class SingleDeviceJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        result = super().authenticate(request)
        if result is None:
            return None

        user, validated_token = result
        token_jti = validated_token.payload.get("jti")

        cached_jti = cache.get(f"user_token_{user.id}")
        # print(f"Request Token (JTI): {token_jti}")
        # print(f"Cached Token (JTI): {cached_jti}")

        if cached_jti != token_jti:
            raise AuthenticationFailed(
                {
                    "detail": "Session expired or logged in from another device.",
                    "code": "authentication_failed",
                }
            )

        return user, validated_token
