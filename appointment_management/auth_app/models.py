from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, Permission
from django.utils import timezone  
from django.utils.translation import gettext_lazy as _  
from .manager import CustomUserManager
from django.conf import settings

class CommonFields(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Roles(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.name
    
class User(AbstractBaseUser,PermissionsMixin,CommonFields):
    username = models.CharField(max_length=255, null=True, blank=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(verbose_name='Email', max_length=255, unique=True)
    mobile = models.CharField(max_length=255, null=True, blank=True)
    password = models.CharField(max_length=255, null=True, blank=True, default=None)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD ='email'
    objects = CustomUserManager()

    def __str__(self):
        return self.email

    # class Meta:
    #     permissions = (
    #         ("super-admin", "Can Do Anything"),
    #         ("setup-users", "Can add Users to the assigned Locations"),
    #         ("setup-rooms", "Can add Rooms to the assigned Locations"),
    #     )


class Location(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    logo = models.ImageField(upload_to='media/location/logo', null=True, blank=True)

    def __str__(self):
        return self.name

class Admin_locations(CommonFields):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)

    def str__(self):
        return str(self.id)

class Room_type(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)
    location_id = models.ForeignKey(Location, on_delete=models.CASCADE)

    def __str__(self):
        return self.name
    
class Rooms(CommonFields):
    type = models.ForeignKey(Room_type, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.id

class Patient_check_in(CommonFields):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Rooms, on_delete=models.CASCADE)
    reason = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=255, null=True, blank=True)
    total_time = models.TimeField(null=True, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)

    def __str__(self):
        return self.id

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