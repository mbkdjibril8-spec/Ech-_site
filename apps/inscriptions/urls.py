from django.urls import path

from . import views

app_name = "inscriptions"

urlpatterns = [
    path("inscription/", views.inscription, name="inscription"),
    path("inscription/merci/", views.merci, name="merci"),
    path("contact/", views.contact, name="contact"),
]
