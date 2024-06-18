from rest_framework import serializers
from .models import *
from django.contrib.auth.hashers import make_password
from django.conf import settings

################ Superadmin ################
# serializers.py
class CreateSuperadminSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'username', 'email', 'password', 'associated_company']

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)



class CreateCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Companies
        fields = ['id', 'name', 'email', 'address', 'mobile', 'allowded_users', 'logo']

    def create(self, validated_data):
        return Companies.objects.create(**validated_data)

class SubUser_serializer(serializers.ModelSerializer):
    class Meta:
        model = SubUser
        fields = ['id', 'name', 'username', 'email', 'password', 'refUser', 'mobile']

    def create(self, validated_data):
        return SubUser.objects.create(
            email=validated_data['email'],
            mobile = validated_data['mobile'],
            username=validated_data['username'],
            refUser=validated_data['refUser'],
            name=validated_data.get('name', None),
            password=make_password(validated_data['password'])
        )


class Superadmin_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','email','is_superadmin']

################ Admin ################
class Create_admin_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'name', 'email', 'mobile', 'password', 'associated_company']

    def create(self, validated_data):
        return  User.objects.create(
            name = validated_data['name'],
            mobile = validated_data['mobile'],
            email = validated_data['email'],
            associated_company = validated_data['associated_company'],
            username = validated_data['username'],
            password = make_password(validated_data['password'])
        )



class Admin_list_serializer(serializers.ModelSerializer):
    permissionName = serializers.CharField(source='permissionName', read_only=True)

    class Meta:
        model = User
        fields = ['id','name','username','email','mobile','is_active','created_at', 'permissionName']

################ Staff ################
class Create_staff_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields=['id','username','name','mobile','email','password']

    def create(self, validated_data):
        return User.objects.create(
            name = validated_data['name'],
            mobile = validated_data['mobile'],
            email = validated_data['email'],
            username = validated_data['username'],
            password = make_password(validated_data['password'])
        )

class Create_LoginStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserLoginUppdate
        fields=['id','user', 'login_update']


    def create(self, validated_data):
        return UserLoginUppdate.objects.create(**validated_data)
    
class Update_LoginStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserLoginUppdate
        fields = ['login_update']

class Update_SuperAdmin_serializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id','name','mobile','email']


class Update_CompanyUser_serializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id','name','email']
    

class Update_Company_serializer(serializers.ModelSerializer):

    class Meta:
        model = Companies
        fields = ['id','name','email', 'mobile', 'address', 'allowded_users', 'logo']

class Update_SubUser_serializer(serializers.ModelSerializer):
    class Meta:
        model = SubUser
        fields = ['name','email','mobile']

################ Location ################
class Create_location_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields=['id','name','address','logo', 'associated_company']

    def create(self, validated_data):
        return Location.objects.create(
            name = validated_data['name'],
            address = validated_data['address'],
            logo = validated_data['logo'],
            associated_company = validated_data['associated_company'],
        )

class Location_list_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id','name','created_at']

################ QUEUES ################

class CreateQueue_serializer(serializers.ModelSerializer):
    class Meta:
        model = Queues
        fields = ['name', 'location']

    def create(self, validated_data):
        return Queues.objects.create(**validated_data)
        

class QueueList_serializer(serializers.ModelSerializer):
    location = serializers.CharField(source='location.name', read_only=True)
    class Meta:
        model = Queues
        fields = ['id', 'name', 'location']

    # def create(self, validated_data):
    #     return Queues.objects.create(**validated_data)
    
################ Rooms ################
class Rooms_list_serializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location.name', read_only=True)
    Queue_name = serializers.CharField(source='queue.name', read_only=True)
    class Meta:
        model = Rooms
        fields = ['id', 'name','created_at', 'location_name', 'Queue_name', 'status', 'queue', 'location']



class Types_list_serializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location_id.name', read_only=True)
    type_name = serializers.CharField(source='type.name', read_only=True)  
    class Meta:
        model = Room_type
        fields = ['id', 'name','type_name','created_at', 'location_name', 'color', 'threshold_time', 'additional_visit']

################ Staff ################
class Staff_list_serializer(serializers.ModelSerializer):
    # location_name = PermissionsAccessTo.objects.filter(user_id='id').values('staffLocation')
    class Meta:
        model = User
        fields = ['id','name','email','mobile','created_at']

################ Update ################
class Update_user_serializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','name','email','mobile']

class Update_location_serializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id','name','address', 'logo']


class Update_room_type_serializer(serializers.ModelSerializer):
    class Meta:
        model = Room_type
        fields = ['id','name', 'location_id', 'color', 'threshold_time', 'additional_visit']

class Update_room_serializer(serializers.ModelSerializer):
    class Meta:
        model = Rooms
        fields = ['id','name', 'location', 'queue']

class Profile_serializer(serializers.ModelSerializer):
    role = serializers.CharField(source='role.name', read_only=True)  
    class Meta:
        model = User
        fields = ['id','role','name','username','email','mobile','is_active','created_at']


class HandlePermissionsSerializer(serializers.ModelSerializer):
    class Meta:
        model= HandlePermissions
        fields= ["permissionName", "user_id", "is_superuser", "to_manageUser", "to_manageRooms"]

    def create(self, validated_data):
        return HandlePermissions.objects.create(**validated_data)
    

class PermissionsAccessSerializer(serializers.ModelSerializer):
    class Meta:
        model= PermissionsAccessTo
        fields= ["user_id", "roomLocation", "userLocation","staffLocation","perm_id"]

    def create(self, validated_data):
        return PermissionsAccessTo.objects.create(**validated_data)
    


class CheckInPatientSerializer(serializers.ModelSerializer):

    class Meta:
        model = CheckInPatient
        fields = ["patient_name", "ref_admin"]

    def create(self, validated_data):
        return CheckInPatient.objects.create(**validated_data)


class PatientsRoomSerializer(serializers.ModelSerializer):

    class Meta:
        model = PatientsRooms
        fields = ["patient_id", "queue", "room_id", "ref_id", "ref_status"]

    def create(self, validated_data):
        return PatientsRooms.objects.create(**validated_data)
    

class CreateVisitTypeSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = VisitTypes
        fields = ["patient_id", "visitType"]

    def create(self, validated_data):
        return VisitTypes.objects.create(**validated_data)
    


class Create_room_serializer(serializers.ModelSerializer):
    class Meta:
        model = Rooms
        fields = ['name', 'location', 'queue']

    def create(self, validated_data):
        return Rooms.objects.create(**validated_data)


class CreateRoomVisitTypes_serializer(serializers.ModelSerializer):
    class Meta:
        model = RoomsVisitType
        fields = ["visitType", "roomId"]

    def create(self, validated_data):
        return RoomsVisitType.objects.create(**validated_data)
    
class RoomTypesList_Serializer(serializers.ModelSerializer):
    name = serializers.CharField(source="visitType.name", read_only=True)
    id = serializers.IntegerField(source="visitType.id", read_only=True)
    class Meta:
        model = RoomsVisitType

        fields = ["visitType", "roomId", "name", "id"]


class UpdateQueue_serializer(serializers.ModelSerializer):

    class Meta:
        model = Queues

        fields = ['name','location']


class UpdatePermissionsSerializer(serializers.ModelSerializer):
    class Meta:
        model= HandlePermissions
        fields= ["permissionName", "user_id", "is_superuser", "to_manageUser", "to_manageRooms"]

    def patch(self, validated_data):
        return HandlePermissions.objects.update(**validated_data)


class PermissionsAccessSerializer(serializers.ModelSerializer):
    class Meta:
        model= PermissionsAccessTo
        fields= ["user_id", "roomLocation", "userLocation","staffLocation","perm_id"]

    def patch(self, validated_data):
        return PermissionsAccessTo.objects.update(**validated_data)
    
class WaitingPatientSerializer(serializers.ModelSerializer):

    class Meta:
        model = WaitingList
        fields = ["patient_name", "queue", "visitType", "ref_id", "ref_status"]

    def create(self, validated_data):
        return WaitingList.objects.create(**validated_data)

