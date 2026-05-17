import logging

from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.apps.category.models import Category
from src.apps.category.models.category_rating import CategoryRating

from .serializers import (
    CategoryPostSerializer,
    CategoryRatingGetSerializer,
    CategoryRatingSerializer,
    CategorySerializer,
)

logger = logging.getLogger(__name__)


@extend_schema(tags=["Category"])
class CategoryViewSet(viewsets.GenericViewSet):
    queryset = Category.objects.select_related("course").prefetch_related("students")
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return CategorySerializer
        return CategoryPostSerializer

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.save()

        logger.info(
            f"Category created: id={category.id}, "
            f"name={category.name}, by={request.user}"
        )
        return Response(
            {"message": "Category Saved Successfully"}, status=status.HTTP_201_CREATED
        )

    def list(self, request):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        logger.info(f"Category list viewed by {request.user}")
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        category = self.get_object()
        serializer = self.get_serializer(category)

        logger.info(f"Category retrieved: id={category.id}, by={request.user}")
        return Response(serializer.data)

    def update(self, request, pk=None):
        category = self.get_object()
        serializer = self.get_serializer(category, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        category = serializer.save()

        logger.info(f"Category updated: id={category.id}, by={request.user}")
        return Response({"message": "Category Updated Successfully"})

    def destroy(self, request, pk=None):
        category = self.get_object()
        category_id = category.id
        category.delete()

        logger.info(f"Category deleted: id={category_id}, by={request.user}")
        return Response(
            {"message": "Category Deleted Successfully"},
            status=status.HTTP_204_NO_CONTENT,
        )


@extend_schema(tags=["Category"])
class CategoryRatingViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet
):
    queryset = CategoryRating.objects.select_related("user", "category")
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return CategoryRatingGetSerializer
        return CategoryRatingSerializer

    def perform_create(self, serializer):
        user = self.request.user
        category = serializer.validated_data["category"]

        if CategoryRating.objects.filter(user=user, category=category).exists():
            logger.warning(
                f"Duplicate rating attempt: user={user}, category_id={category.id}"
            )
            raise ValidationError("Category have already rated this course")

        rating = serializer.save(user=user)
        logger.info(
            f"Category rated: category_id={rating.category.id}, "
            f"rating_id={rating.id}, by={user}"
        )

    def get_queryset(self):
        user = self.request.user
        logger.info(f"Category ratings viewed by {user}")
        return CategoryRating.objects.filter(user=user)
