# import logging
#
# from drf_spectacular.types import OpenApiTypes
# from drf_spectacular.utils import OpenApiParameter, extend_schema
# from rest_framework import mixins, permissions, status, viewsets
# from rest_framework.decorators import action
# from rest_framework.response import Response
#
# from src.apps.chat.models.message import Message
# from src.apps.users.models import Users
#
# from ...apps.chat.models import Chat
# from .serializers import MessageSerializer
# from .serializers.chat import ChatSerializer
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
# @extend_schema(tags=["Chat"])
# class MessageViewSet(
#     mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet
# ):
#     serializer_class = MessageSerializer
#     permission_classes = [permissions.IsAuthenticated]
#
#     def get_queryset(self):
#         user = self.request.user
#         if user.is_staff:
#             logger.info(f"Admin user {user} requested all messages.")
#             return Message.objects.all()
#
#         admin_users = Users.objects.filter(is_staff=True)
#         logger.info(f"User {user} requested their message history with admins.")
#         return Message.objects.filter(
#             sender=user, receiver__in=admin_users
#         ) | Message.objects.filter(sender__in=admin_users, receiver=user)
#
#     def perform_create(self, serializer):
#         sender = self.request.user
#         receiver = serializer.validated_data.get("receiver")
#
#         if not sender.is_staff:
#             receiver = Users.objects.filter(is_staff=True).first()
#
#         message = serializer.save(sender=sender, receiver=receiver)
#         logger.info(
#             f"Message created: id={message.id}, sender={sender}, receiver={receiver}"
#         )
#
#     @action(detail=False, methods=["get"])
#     def conversation(self, request):
#         user_id = request.query_params.get("user_id")
#         if not user_id:
#             logger.warning(f"Conversation request by {request.user} missing 'user_id'.")
#             return Response({"error": "user_id is required"}, status=400)
#
#         messages = Message.objects.filter(
#             sender_id__in=[request.user.id, user_id],
#             receiver_id__in=[request.user.id, user_id],
#         ).order_by("timestamp")
#
#         logger.info(f"Conversation retrieved between {request.user.id} and {user_id}")
#         return Response(MessageSerializer(messages, many=True).data)
#
#
# @extend_schema(tags=["Chat"])
# class ChatViewSet(viewsets.GenericViewSet):
#     serializer_class = ChatSerializer
#     permission_classes = [permissions.IsAuthenticated]
#
#     def get_queryset(self):
#         queryset = Chat.objects.filter(user=self.request.user) | Chat.objects.filter(
#             admin=self.request.user
#         )
#         logger.info(f"Chats listed for user {self.request.user}")
#         return queryset
#
#     def list(self, request):
#         serializer = self.get_serializer(self.get_queryset(), many=True)
#         return Response(serializer.data)
#
#     def create(self, request):
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         chat = serializer.save()
#         logger.info(f"Chat created: id={chat.id}, user={chat.user}, admin={chat.admin}")
#         return Response(self.get_serializer(chat).data, status=status.HTTP_201_CREATED)
#
#     @extend_schema(
#         parameters=[
#             OpenApiParameter(
#                 name="id", type=OpenApiTypes.UUID, location=OpenApiParameter.PATH
#             )
#         ]
#     )
#     def retrieve(self, request, pk=None):
#         chat = self.get_queryset().filter(pk=pk).first()
#         if not chat:
#             logger.warning(f"Chat retrieve failed for id={pk} by {request.user}")
#             return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)
#
#         logger.info(f"Chat retrieved: id={chat.id}, by={request.user}")
#         return Response(self.get_serializer(chat).data)
