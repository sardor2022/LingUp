from rest_framework import serializers

from src.apps.chat.models.message import Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "sender", "receiver", "content"]
        read_only_fields = ["id", "sender"]
