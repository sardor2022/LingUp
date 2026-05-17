from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()

router.register("categories", views.CategoryViewSet, "categories")
router.register("categories-ratings", views.CategoryRatingViewSet, "categories-ratings")

urlpatterns = [
    path("", include(router.urls))
]