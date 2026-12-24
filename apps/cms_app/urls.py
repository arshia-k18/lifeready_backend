from django.urls import path
from .views import CMSContentListView, ContentApprovalListView

app_name = "cms_app"

urlpatterns = [
    path("cms/content/", CMSContentListView.as_view(), name="cms-content-list"),
    path("cms/approvals/", ContentApprovalListView.as_view(), name="cms-approval-list"),
]