from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import FCMToken, Notification
from .serializers import FCMTokenSerializer, NotificationSerializer


class FCMTokenView(generics.GenericAPIView):
    serializer_class = FCMTokenSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response({"detail": "FCM token saved"}, status=200)

    def get(self, request, *args, **kwargs):
        tokens = FCMToken.objects.filter(user=request.user)
        return Response(FCMTokenSerializer(tokens, many=True).data, status=200)


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)