from django.urls import path

from . import views

urlpatterns = [
    path("", views.upload, name="upload"),
    path("chat/", views.chat, name="chat"),
]
