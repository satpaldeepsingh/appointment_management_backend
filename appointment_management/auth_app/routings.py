
from django.urls import re_path, path
from auth_app import consumers

websocket_urlpatterns = [
    path(r'test/', consumers.MyConsumer.as_asgi()),
]   