from rest_framework import serializers

from src.apps.chat.models.chat import Chat
from src.apps.users.models import Users


class ChatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = ["id", "user", "admin", "created_at"]
        read_only_fields = ["id", "created_at", "user", "admin"]

    def create(self, validated_data):
        request = self.context["request"]

        validated_data["user"] = request.user

        if request.user.is_staff:
            validated_data["admin"] = request.user
        else:
            validated_data["admin"] = Users.objects.filter(is_staff=True).first()

        if not validated_data["admin"]:
            raise serializers.ValidationError("No admin user available.")

        return super().create(validated_data)
