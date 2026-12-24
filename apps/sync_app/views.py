from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import DownloadTask, SyncRecord
from .serializers import DownloadTaskSerializer, SyncRecordSerializer


class DownloadTaskListView(generics.ListAPIView):
    serializer_class = DownloadTaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DownloadTask.objects.filter(user=self.request.user)


class SyncProgressView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        return Response({"synced": 0, "conflicts": []}, status=200)

    def get(self, request, *args, **kwargs):
        return Response({"lessons": {}, "scenarios": {}}, status=200)