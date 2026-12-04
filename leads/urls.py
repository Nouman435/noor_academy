from django.urls import path

from . import views

app_name = "leads"

urlpatterns = [
    path("free-trial/", views.free_trial, name="free_trial"),
    path("free-trial/thank-you/", views.thanks, name="thanks"),
    path("contact/", views.contact, name="contact"),
    path("subscribe/", views.subscribe, name="subscribe"),
]
