from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import Course, Part
from .serializers import CourseSerializer, PartSerializer


class CourseListView(generics.ListAPIView):
    queryset = Course.objects.filter(approval_status="published")
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]


class CourseDetailView(generics.RetrieveAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]
    lookup_field = "id"


class PartListView(generics.ListAPIView):
    serializer_class = PartSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        course_id = self.kwargs.get("course_id")
        return Part.objects.filter(course_id=course_id)