from django.shortcuts import render
from rest_framework.views import APIView
from .model_queries import *
from .response import *
from auth_app.models import *
from auth_app.serializers import *
import sys
from django.contrib.auth import login, authenticate, logout
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.conf import settings