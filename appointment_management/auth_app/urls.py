from django.urls import path
from .views import *


urlpatterns = [
      
    # Baisc Global
    path('login/', Login_view.as_view()),
    path('login-company/', LoginWithCompnay_view.as_view()),
    path('login-confirm/', ConfirmLogin_view.as_view()),
    path('create-superadmin/', CreateSuperadmin.as_view()),
    path('send-reset-password-link/', Send_reset_password_link_view.as_view()),
    path('reset-password/', Reset_password_view.as_view()),
    path('logout-user/<int:pk>', LogOutUser_View.as_view()),
    path('logout-user/', LogOutDefaultUser_View.as_view()),


    #  POST
    path('create-company/', CreateCompany_View.as_view()),
    path('create-admin/', Create_admin.as_view()),
    path('create-staff/', Create_staff.as_view()),
    path('create-subuser/', CreateSubUser.as_view()),
    path('create-location/', Create_location.as_view()),
    path('create-queue/', createQueueView.as_view()),
    path('room-type/', Room_type_view.as_view()),
    path('create-room/', Create_room_view.as_view()),
    path('assign-patient/', Assign_patient_view.as_view()),
    path('add-visit-type/<int:pk>', AddVisitType.as_view()),
    path('profile/', Profile_view.as_view()),
    path('checkout-room/', CheckOutRoom_View.as_view()),
    path('generate-location-link/', GenrateLocationLink_View.as_view()),
    path('add-waiting-people/', AssignWaiting_person.as_view()),
    path('move-room/', MovePatientsRoom_View.as_view()),
    path('check-additional-visit/', CheckAdditionalVisit_View.as_view()),
    path('send-daily-report-to-superuser/', SendDailyReport_ToSuperAdmin.as_view()),


    #  GET
    path('admin-list/', Admin_list_view.as_view()),
    path('staff-list/', Staff_list_view.as_view()),
    path('queues-list/', QueuesList_View.as_view()),
    path('location-list/', Location_list_view.as_view()),
    path('room-type-list/', Room_type_list_view.as_view()),
    path('rooms-list/', Rooms_list_view.as_view()),
    path('appointments-list/', GetStaffsRoomsList_view.as_view()),
    path('subusers-list/', SubUserList_view.as_view()),
    path('companies-list/', GetCompanies_View.as_view()),
    path('all-staffrooms-list/', GetStaffLocationALlRooms_View.as_view()),
    path('daily-report/<int:pk>', DailyReportFor_user.as_view()),
    path('daily-user-report/<str:pk>', DailyUserReportFor_user.as_view()),
    path('report-range/<int:pk>', DailyReportRangeFor_user.as_view()),


    # GET ON PK
    path('queues-list/<int:pk>', LocationQueueList_View.as_view()),
    path('visit-type/<int:pk>', RoomTypesList_view.as_view()),  
    path('location-types/<int:pk>', LocationVisitType_View.as_view()),
    path('update-room-type/<int:id>', Update_room_type_view.as_view()),
    path('room-list/<int:pk>', QueueRoomList_view.as_view()),
    path('rooms-details/<str:pk>', GetLocationsRoomList_view.as_view()),
    path('user-details/<int:pk>', getUserDetails_View.as_view()),
    path('location-detail/<int:pk>', GetLocationDetail_View.as_view()),
    path('queue-detail/<int:pk>', GetQueueDetail_View.as_view()),
    path('room-detail/<int:pk>', GetRoomDetail_View.as_view()),
    path('room-detail/<int:pk>', GetRoomDetail_View.as_view()),
    path('visitType-detail/<int:pk>', GetVisitTypeDetail_View.as_view()),
    path('queue-rooms/<int:pk>', GetQueueRooms_View.as_view()),
    path('queue-visit-type/<int:pk>', GetQueueVisitTypes_View.as_view()),
    path('location-appointments-details/<int:pk>', GetLocationRoom_view.as_view()),
    path('get-patient-details/<int:pk>', GetPatientDetials_View.as_view()),
    path('get-subuser-details/<int:pk>', SubUser_view.as_view()),
    path('get-companyusers/<int:pk>', getCompanyUsersList_View.as_view()),
    path('get-company-details/<int:pk>', GetCompanyDetails_View.as_view()),
    path('get-company-user-details/<int:pk>', getCompanyUserDetails_View.as_view()),
    path('location-admin-list/<int:pk>', LocationAdminsList_View.as_view()),
    path('location-queues-list/<int:pk>', LocationQueuesList_View.as_view()),
    path('location-visittypes-list/<int:pk>', LocationVisitTypesList_View.as_view()),
    path('location-rooms-list/<int:pk>', LocationRoomsList_View.as_view()),
    path('location-details/<str:pk>', LocationDetails_View.as_view()),
    path('all-location-vacantrooms/<str:pk>', GetLocationsVacantRooms_View.as_view()),
    path('link-location-vacantrooms/<str:pk>', GetLocationsLinkVacantRooms_View.as_view()),
    path('link-rooms-list/<str:pk>', LinkRooms_list_view.as_view()),
    path('all-rooms-list/<int:pk>', GetLocationALlRooms_View.as_view()),


    #  UPDATE
    path('update-user/<int:id>', Update_user_view.as_view()),
    path('update-queue-details/<int:id>', Update_Queue_view.as_view()),
    path('update-location/<int:id>', Update_location_view.as_view()),
    path('update-room/<int:id>', UpdateRoom_view.as_view()),
    path('update-staff/<int:id>', EditStaffUser_View.as_view()),
    path('update-subuser/<int:pk>', UpdateSubUser_view.as_view()),
    path('update-superadmin/', UpdateSuperAdmin_View.as_view()),
    path('update-companyuser/<int:pk>', UpdateCompanyUser_View.as_view()),
    path('update-company/<int:pk>', UpdateCompany_View.as_view()),


    # DELETE
    path('delete-user/<int:id>', DeleteUser_View.as_view()),
    path('delete-location/<int:id>', DeleteLocation_View.as_view()),
    path('delete-queue/<int:id>', DeleteQueue_View.as_view()),
    path('delete-room/<int:id>', DeleteRoom_View.as_view()),
    path('delete-visit-type/<int:id>', DeleteVisitType_View.as_view()),
    path('delete-sub-user/<int:id>', DeleteSubUser_View.as_view()),
    path('delete-company/<int:id>', DeleteCompany_View.as_view()),


    #  Global
    path('disable-user/<int:id>', Disable_user_view.as_view()),
    path('enable-user/<int:id>', Enable_user_view.as_view()),
    path('disable-display-time/<int:pk>', DisableDisplayTime_View.as_view()),
    path('enable-display-time/<int:pk>', EnableDisplayTime_View.as_view()),
    path('disable-username-required/<int:pk>', DisableUserNameRequired_View.as_view()),
    path('enable-username-required/<int:pk>', EnableUserNameRequired_View.as_view()),
    path('disable-company/<int:pk>', DisableCompany_View.as_view()),
    path('enable-company/<int:pk>', EnableCompany_View.as_view()),
    path('disable-company-user/<int:pk>', DisableCompanyUser_View.as_view()),
    path('enable-company-user/<int:pk>', EnableCompanyUser_View.as_view()),


    # LOGOUT
    path('logout/', Logout_View.as_view()),
    path('login-info/', GetLoginInfo.as_view())

]
