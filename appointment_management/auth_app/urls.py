from django.urls import path, include
from .views import *

urlpatterns = [
    path('create-superadmin/', Create_superadmin.as_view()),
    path('superadmin-login/', Superadmin_login.as_view()),

    path('create-admin/', Create_admin.as_view()),
    path('admin-login/', Admin_login.as_view()),

    path('create-staff/', Create_staff.as_view()),
    path('staff-login/', Staff_login.as_view()),

    # path('create-location/', Create_location.as_view()),
    # path('location-to-admin/', Assign_location_to_admin.as_view()),

    path('create-room/', Create_room.as_view()),
]

