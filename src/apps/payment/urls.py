from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, IsConfirmedViewSet

router = DefaultRouter()
router.register(r'payments', PaymentViewSet, basename='payments')
router.register(r'confirmations', IsConfirmedViewSet, basename='confirmations')

urlpatterns = [
    path('', include(router.urls)),
]