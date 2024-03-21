from rest_framework import serializers
from .models import *
from django.contrib.auth.hashers import make_password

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
        fields=['id','username','email','role']

    def create(self, validated_data):
        return User.objects.create(
            email = validated_data['email'],
            username = validated_data['username'],
            role = validated_data['role'],
        )

################ Staff ################
""" Create Staff """
class Create_staff_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','email','role']

    def create(self, validated_data):
        return User.objects.create(
            email = validated_data['email'],
            username = validated_data['username'],
            role = validated_data['role'],
        )

################ Location ################
""" Create Location """
class Create_location_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields=['id','name','address','image','logo']

    def create(self, validated_data):
        return Location.objects.create(
            name = validated_data['name'],
            address = validated_data['address'],
            logo = validated_data.get('logo', None),
            image = validated_data.get('image', None),
        )
