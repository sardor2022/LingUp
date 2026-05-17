import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.apps.course.models import Course

from ...apps.common.permissions import IsOwnerOrReadOnly
from .serializers import CourseGetSerializer, CourseSerializer

logger = logging.getLogger(__name__)


@extend_schema(tags=["Course"])
class CourseViewSet(viewsets.GenericViewSet):
    serializer_class = CourseSerializer
    queryset = Course.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return CourseGetSerializer
        return CourseSerializer

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        course = serializer.save()
        logger.info(
            f"Course created: "
            f"id={course.id}, "
            f"title={course.title}, "
            f"owner={request.user}"
        )
        return Response(
            {"message": "Course Saved Successfully"}, status=status.HTTP_201_CREATED
        )

    def list(self, request):
        queryset = self.get_queryset()
        logger.info(f"Course list requested by {request.user}")
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        course = self.get_object()
        logger.info(f"Course retrieved: id={course.id}, requested by {request.user}")
        serializer = self.get_serializer(course)
        return Response(serializer.data)

    def update(self, request, pk=None):
        course = self.get_object()
        serializer = self.get_serializer(course, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_course = serializer.save()
        logger.info(
            f"Course updated: id={updated_course.id}, updated by {request.user}"
        )
        return Response({"message": "Course Updated Successfully"})

    def destroy(self, request, pk=None):
        course = self.get_object()
        logger.info(f"Course deleted: id={course.id}, deleted by {request.user}")
        course.delete()
        return Response(
            {"message": "Course Deleted Successfully"},
            status=status.HTTP_204_NO_CONTENT,
        )
