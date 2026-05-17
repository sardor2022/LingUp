from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Payment, IsConfirmed
from .serializers import PaymentSerializer, IsConfirmedSerializer

class PaymentViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

class IsConfirmedViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    queryset = IsConfirmed.objects.all()
    serializer_class = IsConfirmedSerializer