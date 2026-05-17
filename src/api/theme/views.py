import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.api.theme.serializers import ThemeSerializer
from src.apps.theme.models import Theme

logger = logging.getLogger(__name__)


@extend_schema(tags=["Theme"])
class ThemeViewSet(viewsets.GenericViewSet):
    queryset = Theme.objects.select_related("lesson")
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        return ThemeSerializer


    def list(self, request):
        logger.info(f"Theme list requested by {request.user}")
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        theme = self.get_object()
        logger.info(f"Theme retrieved: id={theme.id}, requested by {request.user}")
        serializer = self.get_serializer(theme)
        return Response(serializer.data)

