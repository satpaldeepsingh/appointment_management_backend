from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, Permission
from django.utils import timezone  
from django.utils.translation import gettext_lazy as _  
from .manager import CustomUserManager
from django.conf import settings
from datetime import datetime

class CommonFields(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Roles(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.name
    


class Companies(CommonFields):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    mobile = models.CharField(max_length=255)
    email = models.EmailField(verbose_name='Email', max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    allowded_users = models.IntegerField()
    logo = models.ImageField(upload_to='media/company/logo', null=True, blank=True)

class User(AbstractBaseUser,PermissionsMixin,CommonFields):
    username = models.CharField(max_length=255, null=True, blank=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(verbose_name='Email', max_length=255, unique=True)
    mobile = models.CharField(max_length=255, null=True, blank=True)
    password = models.CharField(max_length=255, null=True, blank=True, default=None)
    is_active = models.BooleanField(default=True)
    is_login = models.BooleanField(default=False)
    company_view_user = models.BooleanField(default=False)
    associated_company = models.ForeignKey(Companies, on_delete=models.CASCADE, null=True, blank=True)
    
    USERNAME_FIELD ='email'
    objects = CustomUserManager()

    def __str__(self):
        return self.email   
    
class UserLoginUppdate(CommonFields):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    login_update=models.TimeField(auto_now_add=True)

class SubUser(CommonFields):
    username = models.CharField(max_length=255, null=True, blank=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(verbose_name='Email', max_length=255, unique=True)
    mobile = models.CharField(max_length=255, null=True, blank=True)
    password = models.CharField(max_length=255, null=True, blank=True, default=None)
    refUser = models.ForeignKey(User, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD ='email'
    objects = CustomUserManager()

    def __str__(self):
        return self.email   
    


    
class Location(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    refID = models.CharField(max_length=255,null=True, blank=True)
    time_display = models.BooleanField(default=True)
    username_required = models.BooleanField(default=True)
    logo = models.ImageField(upload_to='media/location/logo', null=True, blank=True)
    associated_company = models.ForeignKey(Companies, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

class Admin_locations(CommonFields):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)

    def str__(self):
        return str(self.id)

class Queues(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)

    def str__(self):
        return str(self.id)

class Room_type(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)
    location_id = models.ForeignKey(Location, on_delete=models.CASCADE)
    color = models.CharField(max_length=255)
    threshold_time = models.CharField(max_length=255)
    additional_visit = models.BooleanField(default=False)
    def __str__(self):
        return self.name
    
class Rooms(CommonFields):
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, null=True, blank=True)
    queue = models.ForeignKey(Queues, on_delete=models.CASCADE)
    status = models.BooleanField(default=False, null=True, blank=True)

    def __str__(self):
        return self.id

class RoomsVisitType(CommonFields):
    visitType = models.ForeignKey(Room_type, on_delete=models.CASCADE)
    roomId = models.ForeignKey(Rooms, on_delete=models.CASCADE)


# Booking_type = [
#     ('add-on', 'Add On'),
#     ('scheduled', 'Scheduled'),
# ]
ReferenceStatus = [
    ('active', 'Active'),
    ('completed', 'Completed'),
]
class CheckInPatient(CommonFields):
    patient_name = models.CharField(max_length=255)
    ref_admin = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)


class PatientsRooms(CommonFields):
    patient_id = models.ForeignKey(CheckInPatient, on_delete=models.CASCADE)
    queue = models.ForeignKey(Queues, on_delete=models.CASCADE)
    room_id = models.ForeignKey(Rooms, on_delete=models.CASCADE)
    # bookingType = models.TextField(choices=Booking_type)
    patient_status = models.BooleanField(default=True)
    ref_id = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True)
    ref_status = models.TextField(choices=ReferenceStatus, null=True, blank=True)


class VisitTypes(CommonFields):
    patient_id = models.ForeignKey(CheckInPatient, on_delete=models.CASCADE)
    visitType = models.ForeignKey(Room_type, on_delete=models.CASCADE)
    start_time = models.TimeField(default=datetime.now().time())
    end_time = models.TimeField(default="00:00:00")
    ref_status = models.TextField(choices=ReferenceStatus, null=True, blank=True)



class WaitingList(CommonFields):
    patient_name = models.CharField(max_length=255)
    queue = models.ForeignKey(Queues, on_delete=models.CASCADE)
    visitType = models.ForeignKey(Room_type, on_delete=models.CASCADE)
    ref_id = models.ForeignKey(CheckInPatient, on_delete=models.CASCADE, blank=True, null=True)
    ref_status = models.TextField(choices=ReferenceStatus, null=True, blank=True)
    waiting_status = models.BooleanField(default=True)

class HandlePermissions(CommonFields):
    permissionName = models.CharField(max_length=255)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    is_superuser = models.BooleanField(default=False, null=True, blank=True)
    to_manageUser = models.BooleanField(default=False, null=True, blank=True)
    to_manageRooms = models.BooleanField(default=False, null=True, blank=True)


class PermissionsAccessTo(CommonFields):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    perm_id = models.ForeignKey(HandlePermissions, on_delete=models.CASCADE)
    roomLocation = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="room_Location", null=True, blank=True)
    userLocation = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="user_Location", null=True, blank=True)
    staffLocation = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="staff_Location", null=True, blank=True)