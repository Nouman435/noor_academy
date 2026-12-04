from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("login/", views.StaffLoginView.as_view(), name="login"),
    path("logout/", views.staff_logout, name="logout"),
    path("users/<int:pk>/password/", views.user_password, name="user-password"),
    path("", views.dashboard_home, name="home"),
    path("<slug:section>/", views.section_list, name="section"),
    path("<slug:section>/export/", views.section_export, name="export"),
    path("<slug:section>/add/", views.object_create, name="add"),
    path("<slug:section>/<int:pk>/edit/", views.object_edit, name="edit"),
    path("<slug:section>/<int:pk>/delete/", views.object_delete, name="delete"),
]
