from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat, name="chat"),
    path("upload/", views.upload_file, name="chat_upload"),
    path("messages/<str:room>/", views.messages_api, name="messages_api"),
    path("contacts/", views.contacts_api, name="contacts_api"),
]
