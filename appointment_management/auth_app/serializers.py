from rest_framework import serializers
from .models import *
from django.contrib.auth.hashers import make_password

################ Superadmin ################
""" Create superadmin """
class Create_superadmin_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','name','email','password','is_superadmin']

    def create(self, validated_data):
        return User.objects.create(
            email = validated_data['email'],
            is_superadmin = True,
            password = make_password(validated_data['password'])
        )

class Superadmin_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','name','email','is_superadmin']

    


""" Create admin """
class Create_admin_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','email','password','is_admin']

    def create(self, validated_data):
        return User.objects.create(
            email = validated_data['email'],
            is_admin = True,
            password = make_password(validated_data['password'])
        )

""" Create Staff """
class Create_staff_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','email','password','is_staff']

    def create(self, validated_data):
        return User.objects.create(
            email = validated_data['email'],
            is_staff = True,
            password = make_password(validated_data['password'])
        )

""" Create Location """
class Create_location_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields=['id','name','address']

    def create(self, validated_data):
        return Location.objects.create(
            name = validated_data['name'],
            address = validated_data['address'],
        )

""" Assign Location To Admin """
class Assign_location_to_admin_serializer(serializers.ModelSerializer):
    class Meta:
        model = Admin_locations
        fields=['user_id','location_id']

    def create(self, validated_data):
        return Admin_locations.objects.create(
            user_id = validated_data['user_id'],
            location_id = validated_data['location_id'],
        )

""" Create Room """
class Create_room_serializer(serializers.ModelSerializer):
    class Meta:
        model = Rooms
        fields=['user_id','location_id']

    def create(self, validated_data):
        return Admin_locations.objects.create(
            user_id = validated_data['user_id'],
            location_id = validated_data['location_id'],
        )