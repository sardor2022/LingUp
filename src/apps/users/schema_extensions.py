from drf_spectacular.extensions import OpenApiAuthenticationExtension


class SingleDeviceJWTAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "src.apps.users.authentication.SingleDeviceJWTAuthentication"
    name = "JWTAuthentication"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
