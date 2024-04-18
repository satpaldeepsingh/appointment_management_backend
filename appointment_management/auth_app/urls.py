from django.urls import path, include
from .views import *
from . import views

from django.urls import re_path

urlpatterns = [
    path('create-superadmin/', Create_superadmin.as_view()),
    path('login/', Login_view.as_view()),

    path('create-admin/', Create_admin.as_view()),
    path('admin-list/', Admin_list_view.as_view()),
  
    path('create-staff/', Create_staff.as_view()),
    path('staff-list/', Staff_list_view.as_view()),

    path('create-queue/', createQueueView.as_view()),
    path('queues-list/', QueuesList_View.as_view()),
    path('queues-list/<int:pk>', LocationQueueList_View.as_view()),

    path('create-location/', Create_location.as_view()),
    path('location-list/', Location_list_view.as_view()),
    path('update-location/<int:id>', Update_location_view.as_view()),

    path('room-type/', Room_type_view.as_view()),
    path('room-type-list/', Room_type_list_view.as_view()),
    path('visit-type/<int:pk>', RoomTypesList_view.as_view()),
    path('location-types/<int:pk>', LocationVisitType_View.as_view()),
    path('update-room-type/<int:id>', Update_room_type_view.as_view()),

    path('create-room/', Create_room_view.as_view()),
    path('rooms-list/', Rooms_list_view.as_view()),
    path('room-list/<int:pk>', QueueRoomList_view.as_view()),

    path('send-reset-password-link/', Send_reset_password_link_view.as_view()),
    path('reset-password/', Reset_password_view.as_view()),
    
    path('update-user/<int:id>', Update_user_view.as_view()),
    path('disable-user/<int:id>', Disable_user_view.as_view()),
    path('enable-user/<int:id>', Enable_user_view.as_view()),

    path('profile/', Profile_view.as_view()),

    path('assign-patient/', Assign_patient_view.as_view()),
    path('add-visit-type/', AddVisitType.as_view()),
    path('appointments-list/', GetStaffsRoomsList_view.as_view()),
    path('checkout-room/', CheckOutRoom_View.as_view()),


    path('generate-location-link/', GenrateLocationLink_View.as_view()),
    
    path('rooms-details/<str:pk>', GetLocationsRoomList_view.as_view()),


    # path('test/', Test_view.as_view()),



]
