from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("price_list", views.PriceListViewSet, "price_list")
router.register("skill", views.SkillViewSet, "skill")

urlpatterns = [path("", include(router.urls))]
