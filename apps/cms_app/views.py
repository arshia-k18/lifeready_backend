from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import CMSContent, ContentApproval
from .serializers import CMSContentSerializer, ContentApprovalSerializer


class CMSContentListView(generics.ListCreateAPIView):
    serializer_class = CMSContentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CMSContent.objects.all()


class ContentApprovalListView(generics.ListCreateAPIView):
    serializer_class = ContentApprovalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ContentApproval.objects.all()