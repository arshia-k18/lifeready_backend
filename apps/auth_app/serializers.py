from rest_framework import serializers
from .models import School, User, ConsentRecord


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "code", "country", "emergency_number", "active"]


class UserSerializer(serializers.ModelSerializer):
    school = SchoolSerializer(read_only=True)
    is_student = serializers.BooleanField(read_only=True)
    is_teacher = serializers.BooleanField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "school",
            "avatar_url",
            "role",
            "national_id",
            "grade",
            "full_name",
            "age",
            "gender",
            "city",
            "school_name",
            "is_active",
            "consent_given",
            "consent_at",
            "is_student",
            "is_teacher",
        ]
        read_only_fields = [
            "id",
            "email",
            "school",
            "role",
            "is_active",
            "consent_given",
            "consent_at",
            "is_student",
            "is_teacher",
        ]


class LoginSerializer(serializers.Serializer):
    school_code = serializers.CharField(max_length=20)
    national_id = serializers.CharField(max_length=50)
    otp = serializers.CharField(max_length=10)


class ConsentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConsentRecord
        fields = ["id", "consent_type", "given", "created_at"]


class ConsentCreateSerializer(serializers.Serializer):
    consent_given = serializers.BooleanField()
    consent_type = serializers.ChoiceField(
        choices=["parental_social", "data_processing"]
    )