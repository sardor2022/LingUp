from rest_framework import serializers
from .models import Payment, IsConfirmed

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'card_number', 'full_name', 'type']

class IsConfirmedSerializer(serializers.ModelSerializer):
    class Meta:
        model = IsConfirmed
        fields = ['full_name', 'phone', 'telegram_username', 'check_image', 'checked']
        read_only_fields = ['checked']