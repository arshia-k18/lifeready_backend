import uuid

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone


class School(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, unique=True)
    country = models.CharField(max_length=2, default="IR")
    emergency_number = models.CharField(max_length=20, default="115")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "auth_app"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "super_admin")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ("student", "Student"),
        ("teacher", "Teacher"),
        ("school_admin", "School Admin"),
        ("super_admin", "Super Admin"),
    ]

    GENDER_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="users", null=True, blank=True
    )
    avatar_url = models.URLField(blank=True, default="")
    email = models.EmailField(unique=True)
    national_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    # ── Personal info (editable on Profile page) ──
    full_name = models.CharField(max_length=150, blank=True, default="")
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    gender = models.CharField(
        max_length=10, choices=GENDER_CHOICES, blank=True, default=""
    )
    grade = models.PositiveIntegerField(null=True, blank=True)
    city = models.CharField(max_length=100, blank=True, default="")
    # Placeholder — full School system comes later
    school_name = models.CharField(max_length=200, blank=True, default="")

    consent_given = models.BooleanField(default=False)
    consent_at = models.DateTimeField(null=True, blank=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        app_label = "auth_app"
        ordering = ["-date_joined"]

    def __str__(self):
        return self.full_name or self.email

    @property
    def is_student(self):
        return self.role == "student"

    @property
    def is_teacher(self):
        return self.role in ("teacher", "school_admin", "super_admin")


class ConsentRecord(models.Model):
    CONSENT_TYPES = [
        ("parental_social", "Parental / School Consent for Social Features"),
        ("data_processing", "Data Processing Consent"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="consent_records")
    consent_type = models.CharField(max_length=50, choices=CONSENT_TYPES)
    given = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "auth_app"
        unique_together = [("user", "consent_type")]

    def __str__(self):
        return f"{self.user.email} - {self.consent_type} - {self.given}"


class Class(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    grade = models.CharField(max_length=20, blank=True)
    school = models.ForeignKey(
        "auth_app.School",
        on_delete=models.CASCADE,
        related_name="classes",
    )
    teacher = models.ForeignKey(
        "auth_app.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classes_taught",
    )
    students = models.ManyToManyField(
        "auth_app.User",
        blank=True,
        related_name="classes_enrolled",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "classes"
        verbose_name_plural = "classes"

    def __str__(self):
        return f"{self.name} ({self.school_id})"


class EmailVerification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    verified = models.BooleanField(default=False)

    class Meta:
        app_label = "auth_app"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.email} - {self.code} - {'✓' if self.verified else '—'}"