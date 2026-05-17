# import logging
#
# from drf_spectacular.types import OpenApiTypes
# from drf_spectacular.utils import OpenApiParameter, extend_schema
# from rest_framework import permissions, viewsets
# from rest_framework.decorators import action
# from rest_framework.response import Response
#
# from src.apps.notification.models import Notification
#
# from .serializers import NotificationSerializer
#
# logger = logging.getLogger(__name__)
#
#
# @extend_schema(
#     parameters=[
#         OpenApiParameter(
#             name="id",
#             type=OpenApiTypes.UUID,
#             location=OpenApiParameter.PATH,
#             description="UUID of the message",
#         )
#     ]
# )
# @extend_schema(tags=["Notification"])
# class NotificationViewSet(viewsets.ModelViewSet):
#     serializer_class = NotificationSerializer
#     permission_classes = [permissions.IsAuthenticated]
#
#     def get_queryset(self):
#         logger.info(f"Notification list requested by {self.request.user}")
#         return Notification.objects.filter(user=self.request.user).order_by(
#             "-created_at"
#         )
#
#     def retrieve(self, request, *args, **kwargs):
#         notification = self.get_object()
#         logger.info(
#             f"Notification retrieved: id={notification.id}, requested by {request.user}"
#         )
#         return super().retrieve(request, *args, **kwargs)
#
#     def update(self, request, *args, **kwargs):
#         notification = self.get_object()
#         logger.info(
#             f"Notification updated: id={notification.id}, updated by {request.user}"
#         )
#         return super().update(request, *args, **kwargs)
#
#     def destroy(self, request, *args, **kwargs):
#         notification = self.get_object()
#         logger.info(
#             f"Notification deleted: id={notification.id}, deleted by {request.user}"
#         )
#         return super().destroy(request, *args, **kwargs)
#
#     @action(detail=False, methods=["patch"])
#     def mark_all_as_read(self, request):
#         updated_count = Notification.objects.filter(
#             user=request.user, is_read=False
#         ).update(is_read=True)
#         logger.info(f"{updated_count} notifications marked as read by {request.user}")
#         return Response({"status": f"{updated_count} notifications marked as read"})
