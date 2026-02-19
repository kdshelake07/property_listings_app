from django.urls import path

from accounts.views import (
    AgentDashboardView,
    DashboardView,
    DeleteInquiryView,
    DeveloperDashboardView,
    EditProfileView,
    LoginView,
    LogoutView,
    RegisterView,
    UpgradeRoleView,
)

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("dashboard/agent/", AgentDashboardView.as_view(), name="agent_dashboard"),
    path(
        "dashboard/developer/",
        DeveloperDashboardView.as_view(),
        name="developer_dashboard",
    ),
    path("profile/edit/", EditProfileView.as_view(), name="edit_profile"),
    path("upgrade/", UpgradeRoleView.as_view(), name="upgrade_role"),
    path(
        "inquiries/<int:inquiry_id>/delete/",
        DeleteInquiryView.as_view(),
        name="delete_inquiry",
    ),
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
