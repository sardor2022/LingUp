from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()

router.register("contact", views.ContactViewSet, "contact")

urlpatterns = [path("", include(router.urls))]
