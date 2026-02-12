from django.urls import path

from accounts.views import (
    agent_dashboard,
    dashboard,
    delete_inquiry,
    developer_dashboard,
    edit_profile,
    login,
    logout,
    register,
    upgrade_role,
)

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
    path('dashboard/agent/', agent_dashboard, name='agent_dashboard'),
    path('dashboard/developer/', developer_dashboard, name='developer_dashboard'),
    path('profile/edit/', edit_profile, name='edit_profile'),
    path('upgrade/', upgrade_role, name='upgrade_role'),
    path('inquiries/<int:inquiry_id>/delete/', delete_inquiry, name='delete_inquiry'),
    path('register/', register, name='register'),
    path('login/', login, name='login'),
    path('logout/', logout, name='logout'),
]
