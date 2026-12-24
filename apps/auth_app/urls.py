from django.urls import path
from .views import (
    SchoolCodeLoginView,
    RegisterView,
    EmailLoginView,
    SendVerificationCodeView,
    VerifyCodeView,
    MeView,
    ConsentView,
)

app_name = "auth_app"

urlpatterns = [
    path("auth/school-code/login/", SchoolCodeLoginView.as_view(), name="school-code-login"),
    path("auth/send-code/", SendVerificationCodeView.as_view(), name="send-code"),
    path("auth/verify-code/", VerifyCodeView.as_view(), name="verify-code"),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", EmailLoginView.as_view(), name="login"),
    path("auth/me/", MeView.as_view(), name="me"),
    path("auth/consent/", ConsentView.as_view(), name="consent"),
]