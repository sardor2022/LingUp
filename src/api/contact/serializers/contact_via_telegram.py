from rest_framework import serializers

from src.apps.contact.models import Contact


class ContactViaTelegramSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Contact
        fields = ["id", "tg_id", "full_name", "phone_number", "description"]
