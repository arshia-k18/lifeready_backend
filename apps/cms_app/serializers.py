from rest_framework import serializers
from .models import CMSContent, ContentApproval


class CMSContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CMSContent
        fields = "__all__"


class ContentApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentApproval
        fields = "__all__"