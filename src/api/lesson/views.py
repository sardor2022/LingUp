import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.api.lesson.serializers import LessonPostSerializer, LessonSerializer
from src.apps.common.permissions import IsOwnerOrReadOnly
from src.apps.lesson.models import Lesson

logger = logging.getLogger(__name__)


@extend_schema(tags=["Lesson"])
class LessonViewSet(viewsets.GenericViewSet):
    serializer_class = LessonSerializer
    queryset = Lesson.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return LessonSerializer
        return LessonPostSerializer

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lesson = serializer.save()
        logger.info(
            f"Lesson created: "
            f"id={lesson.id}, title={lesson.title}, owner={request.user}"
        )
        return Response(
            {"message": "Lesson Saved Successfully"}, status=status.HTTP_201_CREATED
        )

    def list(self, request):
        queryset = self.get_queryset()
        logger.info(f"Lesson list requested by {request.user}")
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        lesson = self.get_object()
        logger.info(f"Lesson retrieved: id={lesson.id}, requested by {request.user}")
        serializer = self.get_serializer(lesson)
        return Response(serializer.data)

    def update(self, request, pk=None):
        lesson = self.get_object()
        serializer = self.get_serializer(lesson, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_lesson = serializer.save()
        logger.info(
            f"Lesson updated: id={updated_lesson.id}, updated by {request.user}"
        )
        return Response({"message": "Lesson Updated Successfully"})

    def destroy(self, request, pk=None):
        lesson = self.get_object()
        logger.info(f"Lesson deleted: id={lesson.id}, deleted by {request.user}")
        lesson.delete()
        return Response(
            {"message": "Lesson Deleted Successfully"},
            status=status.HTTP_204_NO_CONTENT,
        )
