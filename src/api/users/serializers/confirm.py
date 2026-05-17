from django.utils import timezone
from rest_framework import serializers

from src.apps.users.models import Code


class ConfirmSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=6)

    def validate_code(self, value):
        try:
            code_obj = Code.objects.select_related("user").get(code=value)
        except Code.DoesNotExist:
            raise serializers.ValidationError("Code is not correct")

        if code_obj.expired_time < timezone.now():
            raise serializers.ValidationError("Code has expired")

        self.code_instance = code_obj
        return value
