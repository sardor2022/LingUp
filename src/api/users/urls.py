from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

from . import views

router = DefaultRouter()

router.register("register", views.RegisterViewSet, "register")
router.register("users", views.UsersListViewSet, "users")
router.register("confirm", views.ConfirmViewSet, "confirm")
router.register("forgot-password", views.ForgotPasswordViewSet, "forgot-password")
router.register("restore-password", views.RestorePasswordViewSet, "restore-password")
router.register("", views.LogoutViewSet, "logout")
router.register("user-data", views.UserTelegramDataViewSet, "user-data")
router.register("user_image", views.UserImageViewSet, "user_image")
router.register("timer", views.TimerViewSet, "timer")
router.register("user", views.UserProfileViewSet, "user")

urlpatterns = [
    path("", include(router.urls)),
    path("login/", views.CustomLoginView.as_view(), name="token_obtain_pair"),
    path("login-token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
