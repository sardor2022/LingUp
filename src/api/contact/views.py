import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from src.apps.common.pagination import CustomPagination
from src.apps.common.telegram import format_contact_payload, send_message
from src.apps.contact.models import Contact

from .serializers import ContactSerializer, ContactViaTelegramSerializer

logger = logging.getLogger(__name__)


@extend_schema(tags=["Contact"])
class ContactViewSet(viewsets.GenericViewSet):
    serializer_class = ContactSerializer
    queryset = Contact.objects.all().order_by("id")
    pagination_class = CustomPagination

    def get_permissions(self):
        if self.action in ["create", "contact_via_bot", "get_contact_via_bot"]:
            return [AllowAny()]
        return [IsAuthenticated()]

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contact = serializer.save()

        logger.info(
            "New contact created: id=%s, email=%s",
            contact.id,
            getattr(contact, "email", None),
        )

        title = "🆕 New Contact Submission"
        fields_for_tg = dict(serializer.validated_data)
        # fields_for_tg["id"] = contact.id

        if "phone_number" in fields_for_tg and fields_for_tg["phone_number"]:
            fields_for_tg["phone_number"] = f"{fields_for_tg['phone_number']}"

        message_text = format_contact_payload(title, fields_for_tg)

        ok = send_message(message_text)
        if not ok:
            logger.error(
                "Failed to send Telegram notification for contact id=%s", contact.id
            )

        return Response(
            {"message": "Your Contact Saved successfully"},
            status=status.HTTP_201_CREATED,
        )

    def list(self, request):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)

        logger.info(
            "Contact list requested by %s",
            request.user if request.user.is_authenticated else "Anonymous",
        )

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=["post"], detail=False, url_path="contact_via_bot")
    def contact_via_bot(self, request):
        serializer = ContactViaTelegramSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        # print(serializer)
        return Response({"message": "Contact Saved Successfully"})

    @action(methods=["get"], detail=False, url_path="get_contact_via_bot")
    def get_contact_via_bot(self, request):
        tg_id = request.query_params.get("tg_id")
        if not tg_id:
            return Response(
                {"error": "Telegram ID required"}, status=status.HTTP_400_BAD_REQUEST
            )

        qs = self.get_queryset().filter(tg_id=tg_id)
        if not qs.exists():
            return Response(
                {"error": "No contact found"}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = ContactViaTelegramSerializer(qs, many=True)
        return Response(serializer.data)
