from django.urls import path, include
from .views import *

urlpatterns = [
    path('create-superadmin/', Create_superadmin.as_view()),
    path('superadmin-login/', Superadmin_login.as_view()),

    path('create-admin/', Create_admin.as_view()),
    path('admin-login/', Admin_login.as_view()),

    path('create-staff/', Create_staff.as_view()),
    path('staff-login/', Staff_login.as_view()),

    path('create-location/', Create_location.as_view()),

    path('create-room/', Create_room_view.as_view()),

    path('send-reset-password-link/', Send_reset_password_link_view.as_view()),
    path('reset-password/', Reset_password_view.as_view()),
]

