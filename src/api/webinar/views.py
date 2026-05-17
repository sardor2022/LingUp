# import logging
#
# from drf_spectacular.utils import extend_schema
# from rest_framework import status, viewsets
# from rest_framework.permissions import AllowAny, IsAuthenticated
# from rest_framework.response import Response
#
# from src.apps.webinar.models import Webinar
#
# from .serializers import WebinarSerializer
#
# logger = logging.getLogger(__name__)
#
#
# @extend_schema(tags=["Webinar"])
# class WebinarViewSet(viewsets.GenericViewSet):
#     serializer_class = WebinarSerializer
#     queryset = Webinar.objects.all()
#
#     def get_permissions(self):
#         if self.action in ["create"]:
#             return [IsAuthenticated()]
#         return [AllowAny()]
#
#     def list(self, request):
#         logger.info(
#             f"Webinar list requested by user_id={getattr(request.user, 'id', None)}"
#         )
#         queryset = self.get_queryset()
#         serializer = self.get_serializer(queryset, many=True)
#         logger.debug(f"Returned {len(serializer.data)} webinars")
#         return Response(serializer.data, status=status.HTTP_200_OK)
#
#     def retrieve(self, request, pk=None):
#         logger.info(
#             f"Webinar retrieve request: "
#             f"pk={pk} by user_id={getattr(request.user, 'id', None)}"
#         )
#
#         webinar = self.get_object()
#         if not webinar:
#             logger.warning(f"Webinar not found: pk={pk}")
#             return Response(
#                 {"error": "Webinar not found"}, status=status.HTTP_404_NOT_FOUND
#             )
#
#         serializer = self.get_serializer(webinar)
#         return Response(serializer.data, status=status.HTTP_200_OK)
#
#     def create(self, request):
#         logger.info(f"Webinar creation attempt by user_id={request.user.id}")
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         webinar = serializer.save()
#         logger.info(
#             f"Webinar created successfully: "
#             f"id={webinar.id} by user_id={request.user.id}"
#         )
#         return Response(
#             {"message": "Webinar Created Successfully"}, status=status.HTTP_201_CREATED
#         )
