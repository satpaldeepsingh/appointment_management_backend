from rest_framework import serializers
from .models import *
from django.contrib.auth.hashers import make_password
from django.conf import settings

################ Superadmin ################
""" Create superadmin """
class Create_superadmin_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','email','password','role']

    def create(self, validated_data):
        return User.objects.create(
            email = validated_data['email'],
            username = validated_data['username'],
            role = validated_data['role'],
            password = make_password(validated_data['password'])
        )


class Superadmin_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','email','is_superadmin']

################ Admin ################
""" Create admin """
class Create_admin_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','name','email','mobile','role']

    def create(self, validated_data):
        return User.objects.create(
            username = validated_data['username'],
            name = validated_data['name'],
            email = validated_data['email'],
            mobile = validated_data['mobile'],
            role = validated_data['role'],
        )
""" Admins list """
class Admin_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','name','username','email','mobile','is_active','created_at']

################ Staff ################
""" Create Staff """
class Create_staff_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','name','mobile','email','role']

    def create(self, validated_data):
        return User.objects.create(
            name = validated_data['name'],
            mobile = validated_data['mobile'],
            email = validated_data['email'],
            username = validated_data['username'],
            role = validated_data['role'],
        )

################ Location ################
""" Create Location """
class Create_location_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields=['id','name','address','logo']

    def create(self, validated_data):
        return Location.objects.create(
            name = validated_data['name'],
            address = validated_data['address'],
            logo = validated_data['address'],
        )

""" Admins list """
class Location_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id','name','created_at']

""" Rooms list """
class Rooms_list_serializer(serializers.ModelSerializer):
    type_name = serializers.CharField(source='type.name', read_only=True)  
    class Meta:
        model = Rooms
        fields = ['id', 'name','type_name','created_at']

class Staff_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','name','email','mobile','created_at']
