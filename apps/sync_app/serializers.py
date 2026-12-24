from rest_framework import serializers
from .models import DownloadTask, SyncRecord


class DownloadTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = DownloadTask
        fields = "__all__"


class SyncRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncRecord
        fields = "__all__"