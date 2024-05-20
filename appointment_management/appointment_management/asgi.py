"""
ASGI config for appointment_management project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/howto/deployment/asgi/
"""
import os
from django.core.asgi import get_asgi_application

from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path
from auth_app.consumers import *


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'appointment_management.settings')

# application = get_asgi_application()

application = ProtocolTypeRouter({
      "http": get_asgi_application(),
       "websocket": URLRouter([
            path('', MyConsumer.as_asgi()),
            # path(r'message', messageBack.as_asgi())
      ])
})

