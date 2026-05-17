import logging

from django.db.models import Count
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from src.apps.price.models import PriceList, Skill

from ...apps.common.permissions import IsOwnerOrReadOnly
from .serializers import (
    PriceListSerializer,
    SkillSerializer,
    PriceListRuSerializer,
    PriceListUzSerializer,
    SkillRuSerializer,
    SkillUzSerializer, LessonCountSerializer
)

logger = logging.getLogger(__name__)


@extend_schema(tags=["Price"])
class PriceListViewSet(viewsets.GenericViewSet):
    queryset = PriceList.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_permissions(self):
        if self.action in ["list", "retrieve", "price_list_uz", "price_list_ru"]:
            return [AllowAny()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action in ['price_list_uz']:
            return PriceListUzSerializer
        elif self.action in ['price_list_ru']:
            return PriceListRuSerializer
        return PriceListSerializer

    def list(self, request):
        logger.info(f"Price list requested by {request.user}")
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request):
        logger.info(f"Price list creation requested by {request.user}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        logger.info(f"Price list created by {request.user}")
        return Response(
            {"message": "PriceList Saved Successfully"}, status=status.HTTP_201_CREATED
        )

    def retrieve(self, request, *args, **kwargs):
        price_list = self.get_object()
        logger.info(
            f"Price list retrieved: id={price_list.id}, requested by {request.user}"
        )
        serializer = self.get_serializer(price_list)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=['get'], detail=False, url_path='price_list_uz')
    def price_list_uz(self, request):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(methods=['get'], detail=False, url_path='price_list_ru')
    def price_list_ru(self, request):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(methods=["get"], detail=False, url_path="get_count")
    def get_count(self, request):
        logger.info(f"Lesson/Users count requested by {request.user}")
        queryset = PriceList.objects.annotate(
            lesson_count=Count("category__lesson__id"),
            users_count=Count("category__students"),
        ).values("category__lesson__id", "lesson_count", "category_id", "users_count")
        serializer = LessonCountSerializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Skill"])
class SkillViewSet(viewsets.GenericViewSet):
    serializer_class = SkillSerializer
    queryset = Skill.objects.select_related('price_list')
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ["list", "retrieve", 'skill_uz', "skill_ru"]:
            return [AllowAny()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action in ['skill_uz']:
            return SkillUzSerializer
        elif self.action in ['skill_ru']:
            return SkillRuSerializer
        return SkillSerializer

    def list(self, request):
        logger.info(f"Skill list requested by {request.user}")
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request):
        logger.info(f"Skill creation requested by {request.user}")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        logger.info(f"Skill created by {request.user}")
        return Response(
            {"message": "Skill Saved Successfully"}, status=status.HTTP_201_CREATED
        )

    def retrieve(self, request, *args, **kwargs):
        skill = self.get_object()
        logger.info(f"Skill retrieved: id={skill.id}, requested by {request.user}")
        serializer = self.get_serializer(skill)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=['get'], detail=False, url_path='skill_uz')
    def skill_uz(self, request):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(methods=['get'], detail=False, url_path='skill_ru')
    def skill_ru(self, request):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
