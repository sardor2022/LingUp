from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers


class RestorePasswordSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)

    def validate(self, data):
        password = data["password"]
        password_confirm = data["password_confirm"]

        if password != password_confirm:
            raise serializers.ValidationError("Password do not match")

        validate_password(password)

        return data

    def save(self, **kwargs):
        user = self.context.get("user")
        if not user:
            raise serializers.ValidationError("User not found.")
        user.set_password(self.validated_data["password"])
        user.save()
        return user
