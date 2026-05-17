from django.urls import include, path

urlpatterns = [
    path("", include("src.api.contact.urls")),
    path("auth/", include("src.api.users.urls")),
    path("course/", include("src.api.course.urls")),
    path("lesson/", include("src.api.lesson.urls")),
    path("theme/", include("src.api.theme.urls")),
    path("category/", include("src.api.category.urls")),
    path("", include("src.api.price.urls")),
    path("", include("src.api.notification.urls")),
    path("", include("src.api.chat.urls")),
    path("", include("src.api.webinar.urls")),
    path("", include("src.apps.payment.urls")),
]
