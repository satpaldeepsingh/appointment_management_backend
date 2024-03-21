from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin 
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
    email = models.EmailField(verbose_name='Email', max_length=255, unique=True)
    password = models.CharField(max_length=255, null=True, blank=True, default=None)
    role = models.ForeignKey(Roles, on_delete=models.CASCADE)
    # is_superadmin = models.BooleanField(default=False, null=True, blank=True)
    # is_admin = models.BooleanField(default=False, null=True, blank=True)
    # is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD ='email'
    objects = CustomUserManager()

    def __str__(self):
        return self.email

class Location(CommonFields):
    name = models.CharField(max_length=255, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    logo = models.ImageField(upload_to='location/logo', null=True, blank=True)
    image = models.ImageField(upload_to='location/image', null=True, blank=True)

    def __str__(self):
        return self.name

class Admin_locations(CommonFields):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)

    def __str__(self):
        return self.id

class Rooms(CommonFields):
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.id

