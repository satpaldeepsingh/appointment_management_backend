from django.contrib import admin
from .models import *

@admin.register(User)
class UserModelAdmin(admin.ModelAdmin):
    list_display = ('id','username','email','role','is_active')

@admin.register(Location)
class LocationModelAdmin(admin.ModelAdmin):
    list_display = ('id','name','address','logo','image')

@admin.register(Admin_locations)
class Admin_LocationsModelAdmin(admin.ModelAdmin):
    list_display = ('id','user','location')

@admin.register(Rooms)
class RoomsModelAdmin(admin.ModelAdmin):
    list_display = ('id','location','name','description')