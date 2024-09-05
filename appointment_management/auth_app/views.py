from appointment_management.package import *
from .helper import *
import json
from itertools import zip_longest
from django.utils.timezone import now
import csv
import tempfile
data = {}
################## Create ##################
""" Create SuperAdmin """
# views.py
class CreateSuperadmin(APIView):

    def post(self, request):
        try:
            fields = ['email', 'password', 'name']
            payload = request.data.copy()  # Make a mutable copy of the payload
            print(payload)
            # Ensure password has a default value if not provided
            if not payload.get('password') or str(payload['password']).strip() == '':
                payload['password'] = 'AccessHandle!()09^^'

            # Ensure associated_company is None if not provided
            if not payload.get('associated_company') or str(payload['associated_company']).strip() == '':
                payload['associated_company'] = None

            # Validate required fields
            for key in fields:
                if not payload.get(key) or str(payload[key]).strip() == '':
                    return bad_response(f"{key} is required")

            if is_obj_exists(User, {'email': payload['email']}):
                return bad_response("Email already exists!")
            if payload['associated_company']:
                checkCompanyUsers = User.objects.filter(associated_company=payload['associated_company'], is_superuser=True).values().count()
                if checkCompanyUsers >= 2:
                    return bad_response("You can add only one Superuser for the Company.")
            payload['username'] = create_username(payload['email'])

            serializer = CreateSuperadminSerializer(data=payload)
            if serializer.is_valid():
                user_instance = serializer.save()
                user_instance.is_superuser = True
                user_instance.save()
                if payload['associated_company']:
                    encoded_id = encode_(user_instance.id)
                    if settings.HOST == "LOCAL":
                        link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                    else:
                        link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                    response = send_reset_password_link(user_instance.username, user_instance.email, link)
                    if response['status'] == 400:
                        return bad_response(response['message'])
                    else:
                        update_model_obj(User, {'email': payload['email']}, {'updated_at': current_datetime()})
                        return success_response("success")
                else:
                    return success_response("success")

            else:
                return bad_response(serializer.errors)  # Return detailed validation errors

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(f"{str(e)} in line {str(exc_tb.tb_lineno)}")

class CreateCompany_View(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # ['name', 'email', 'mobile', 'permission', 'locations', 'associated_company']
            fields = ['email', 'mobile', 'name', 'address', 'allowded_users', 'logo']
            payload = request.data.copy()  # Make a mutable copy of the payload
            
            for key in fields:
                if not payload.get(key) or str(payload[key]).strip() == '':
                    return bad_response(f"{key} is required")
            
            if is_obj_exists(Companies, {'email': payload['email']}):
                return bad_response("Comapny already exisists with this email!")
            
            serializers = CreateCompanySerializer(data=payload)
            if serializers.is_valid():
                comapnySerializer = serializers.save()
                print(comapnySerializer)
                payload['location'] = payload['address']
                payload['username'] = create_username(payload['email'])
                payload['associated_company'] = comapnySerializer.id
                payload['password'] = "&^^7!f000234**%77^^"
                adminSerializer = Create_admin_serializer(data=payload)
                if adminSerializer.is_valid():
                    user_instance = adminSerializer.save()
                    user_instance.is_superuser = True
                    user_instance.company_view_user = True
                    user_instance.save()
                    return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


""" Create Admin's Staff """
class Create_staff(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name','email','mobile', "location_id", "associated_company"]
            payload = request.data
            locations = json.loads(payload['location_id'])
            
            for k in fields:
                if not k in payload or str(payload[k]).strip() == '':
                    return bad_response(k+" is required")            
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)
            staff_locations = locations['staffLocation']

            payload['username'] = create_username(payload['email'])
            payload['password'] = "&^^7!f000234**%77^^"
            
            associated_company = Companies.objects.filter(id=payload['associated_company']).values('allowded_users')[0]
            checkCompanyUsers = User.objects.filter(associated_company=payload['associated_company']).values().count()
            if checkCompanyUsers >= associated_company['allowded_users']:
                print(checkCompanyUsers >= associated_company['allowded_users'])
                return bad_response("You have exceeded the maximum number of adding users.")
            # creating staff 
            serializer = Create_admin_serializer(data=payload)
            if serializer.is_valid():
                user_instance = serializer.save()
                superPayload = {}
                superPayload['permissionName'] = 'staff'
                superPayload['user_id'] = user_instance.id
                permissionsSub = HandlePermissionsSerializer(data=superPayload)
                if permissionsSub.is_valid():
                    permissions_Ins = permissionsSub.save()
                    permissionLocationAccess = {}
                    user_locations = locations['userLocation']
                    room_locations = locations['roomLocation']
                    staff_locations = locations['staffLocation']
                    for user_loc, room_loc, staff_loc in zip_longest(user_locations, room_locations, staff_locations, fillvalue=None):
                        permissionLocationAccess = {'userLocation': user_loc, 'roomLocation': room_loc, 'staffLocation': staff_loc}
                        permissionLocationAccess['user_id'] = user_instance.id  
                        permissionLocationAccess['perm_id'] = permissions_Ins.id
                        addAccess = PermissionsAccessSerializer(data=permissionLocationAccess)
                        if addAccess.is_valid():
                            addAccess.save()
                        permissionLocationAccess = {}
                encoded_id = encode_(user_instance.id)
                if settings.HOST == "LOCAL":
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                else:
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                response = send_reset_password_link(user_instance.username, user_instance.email, link)
                if response['status'] == 400:
                    return bad_response(response['message'])
                else:
                    update_model_obj(User, {'email': payload['email']}, {'updated_at': current_datetime()})
                    return success_response("success")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
           

""" Create Admin with location and assign location to admin """
class Create_admin(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name', 'email', 'mobile', 'permission', 'locations', 'associated_company']
            payload = request.data
            print(payload)
            permissions = json.loads(payload['permission'])
            locations = json.loads(payload['locations'])
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")

            if is_obj_exists(User, {'email': payload['email']}):
                return bad_response("Email already exists!")

            payload = request.data.copy()
            payload['username'] = create_username(payload['email'])
            payload['password'] = "&^^7!f000234**%77^^"
            associated_company = Companies.objects.filter(id=payload['associated_company']).values('allowded_users')[0]
            checkCompanyUsers = User.objects.filter(associated_company=payload['associated_company']).values().count()
            if checkCompanyUsers >= associated_company['allowded_users']:
                print(checkCompanyUsers >= associated_company['allowded_users'])
                return bad_response("You have exceeded the maximum number of adding users.")

            serializer = Create_admin_serializer(data=payload)
            if serializer.is_valid():
                user_instance = serializer.save()
                
                if permissions['permission'] == "superadmin":
                    user_instance.is_superuser = True
                    user_instance.save() 
                else:
                    superPayload = {}
                    superPayload['permissionName'] = permissions['permission']
                    superPayload['user_id'] = user_instance.id
                    superPayload['is_superuser'] = False
                    if permissions['permission'] == "userAccess":
                        superPayload['to_manageUser'] = True
                        superPayload['to_manageRooms'] = False
                    if permissions['permission'] == "roomAccess":
                        superPayload['to_manageUser'] = False
                        superPayload['to_manageRooms'] = True
                    if permissions['permission'] == "UserRoomAccess":
                        superPayload['to_manageUser'] = True
                        superPayload['to_manageRooms'] = True
                    if permissions['permission'] == "staff":
                        superPayload['to_manageUser'] = False
                        superPayload['to_manageRooms'] = False
                    permissionsSub = HandlePermissionsSerializer(data=superPayload)
                    if permissionsSub.is_valid():
                        permissions_Ins = permissionsSub.save()
                        permissionLocationAccess = {}
                        user_locations = locations['userLocation']
                        room_locations = locations['roomLocation']
                        staff_locations = locations['staffLocation']
                        for user_loc, room_loc, staff_loc in zip_longest(user_locations, room_locations, staff_locations, fillvalue=None):
                            permissionLocationAccess = {'userLocation': user_loc, 'roomLocation': room_loc, 'staffLocation': staff_loc}
                            permissionLocationAccess['user_id'] = user_instance.id  
                            permissionLocationAccess['perm_id'] = permissions_Ins.id
                            addAccess = PermissionsAccessSerializer(data=permissionLocationAccess)
                            if addAccess.is_valid():
                                addAccess.save()
                            permissionLocationAccess = {}
                encoded_id = encode_(user_instance.id)
                if settings.HOST == "LOCAL":
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                else:
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                response = send_reset_password_link(user_instance.username, user_instance.email, link)
                if response['status'] == 400:
                    return bad_response(response['message'])
                else:
                    update_model_obj(User, {'email': payload['email']}, {'updated_at': current_datetime()})
                    return success_response("success")
            else:
                return bad_response(serializer.errors)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e) + " in line " + str(exc_tb.tb_lineno))

class CreateSubUser(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name', 'email', 'mobile']
            payload = request.data.copy()
            payload['refUser'] = request.user.id
            payload['password'] = "&^^7!f000234**%77^^"
            payload['username'] = create_username(payload['email'])

            for key in fields:
                if key not in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")
            
            
            serializer = SubUser_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                return success_response("success")
            else:
                return bad_response(serializer.errors)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e) + " in line " + str(exc_tb.tb_lineno))


""" Create Location """
class Create_location(APIView):
    permission_classes = [IsAuthenticated
                          ]
    def post(self, request):
        try:
            fields = ['name','address','logo', 'associated_company']
            payload = request.data
            
            #checking is user is superadmin
            if request.user.is_superuser:
                # return bad_response("You don't have Permission to create new location.")
            
                for key in fields:
                    if not key in payload or str(payload[key]).strip() == '':
                        return bad_response(key+" is required")
                if is_obj_exists(Location, {'name':payload['name']}):
                    return bad_response("Location already exists!")

                # creating location
                serializer = Create_location_serializer(data=payload)
                if serializer.is_valid():
                    serializer.save()
                    data = serializer.data
                    data['logo'] = image_path(data['logo'])
                return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

   
""" Create Room """
class Create_room_view(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # if request.user.is_superuser:
            fields = ['type_id', 'name', 'location', 'queue']
            payload = request.data
            
            for key in fields:
                if key not in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")

            if not is_obj_exists(Location, {'id': payload['location']}):
                return not_found_response("Location does not exist!")
            if is_obj_exists(Rooms, {'name': payload['name'], 'queue': payload['queue']}):
                return not_found_response("Room with this name already exist for that Queue!")
            if not is_obj_exists(Queues, {'id': payload['queue']}):
                return not_found_response("Queue does not exist!")

            serializer = Create_room_serializer(data=payload)
            if serializer.is_valid():
                room_instance = serializer.save()
                
                type_ids = payload['type_id']
                for type_id in type_ids:
                    set_new_payload = {'visitType': type_id, 'roomId': room_instance.id}
                    new_serializer = CreateRoomVisitTypes_serializer(data=set_new_payload)
                    if new_serializer.is_valid():
                        new_serializer.save()
                    else:
                        return bad_response("Failed to save room visit type.")

                return success_response("success", payload)
            else:
                return bad_response("Failed to save room.")

            # else:
            #     return bad_response("You are not allowed to create rooms.")

        except Exception as e:
            return bad_response(str(e) + " in line " + str(sys.exc_info()[2].tb_lineno))


""" Create Room Type """
class Room_type_view(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            
            name = request.data.get('name')
            location_id = request.data.get('location_id')
            color = request.data.get('color')
            threshold_time = request.data.get('threshold_time')
            additional_visit = request.data.get('additional_visit')
            locations_Array = json.loads(location_id)
            additionalVisit = False
            if additional_visit == 'true':
                additionalVisit = True
            if not name or str(name).strip() == '':
                return bad_response("Please enter name")


           
            for location in locations_Array:
                if is_obj_exists(Location, {'id':location}):
                    location = Location.objects.get(id=location)
                else:
                    return bad_response("Location Does not exist !")
                obj = Room_type.objects.create(name=name, location_id=location, color=color, threshold_time=threshold_time, additional_visit=additionalVisit)
                obj.save()
                data = {"id":1, "name":name}
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Admin list """
class Admin_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            data = []
            objects = User.objects.filter(associated_company=request.user.associated_company.id).values().exclude(company_view_user=True).reverse()
            
            for i in objects:
                if i['is_superuser']:
                    i['permission'] = 'super-admin'
                    data.append(i)

                if HandlePermissions.objects.filter(user_id = i['id']).exists():
                    permission = HandlePermissions.objects.filter(user_id = i['id']).values('permissionName')[0]
                    locationNames=[]
                    locations = PermissionsAccessTo.objects.filter(user_id = i['id']).values_list('roomLocation__name', 'staffLocation__name', 'userLocation__name')
                    for jL in locations:
                        for j in jL:
                            if j:
                                locationNames.append(j)
                    i['locations'] = locationNames
                    i['permission'] = permission['permissionName']
                    data.append(i)
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

         
""" Staff list """
class Staff_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        data = []
        try:
            if request.user.is_superuser:
                staff_permissions = HandlePermissions.objects.filter(permissionName='staff').values('user_id')
                staff_user_ids = [permission['user_id'] for permission in staff_permissions]
                staff = User.objects.filter(id__in=staff_user_ids)
                serializer = Staff_list_serializer(staff, many=True)
                for check in serializer.data:
                    Location = PermissionsAccessTo.objects.filter(user_id=check['id']).values('staffLocation__name')[0]
                    check['location_name'] = Location['staffLocation__name']
                return success_response("success", serializer.data)
            else:
                staff_member_qs = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('userLocation_id')
                total_user_locations = []
                for member in staff_member_qs:
                    if member['userLocation_id']:
                        members_qs = PermissionsAccessTo.objects.filter(staffLocation_id=member['userLocation_id']).values("user_id")
                        total_user_locations.extend(members_qs)

                processed_ids = set()
                data = []
                for check in total_user_locations:
                    for user_id in check.values():
                        if user_id not in processed_ids:
                            staff = User.objects.filter(id=user_id)
                            serializer = Staff_list_serializer(staff, many=True)
                            data.extend(serializer.data)
                            processed_ids.add(user_id)  # Add processed user ID to set
                for check in data:
                    Location = PermissionsAccessTo.objects.filter(user_id=check['id']).values('staffLocation__name')[0]
                    check['location_name'] = Location['staffLocation__name']
                return success_response("success", data)


        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

      
""" Location list """
class Location_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):

        try:
            if request.user.is_superuser:
                
                data = Location.objects.filter(associated_company=request.user.associated_company.id).values('id','name','address','logo', 'time_display', 'username_required', 'associated_company')
                for x in data:
                    
                    x['logo'] = image_path(x['logo'])
                return success_response("success", data)
            else:
                permissionCheck = HandlePermissions.objects.filter(user_id=request.user.id).values()[0]
                locationDict = {}

                if permissionCheck['permissionName']=="staff" :
                    locationList = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('staffLocation_id__id', 'staffLocation_id__name', 'staffLocation_id__address', 'staffLocation_id__logo')
                    locationList = list(locationList)
                    for location in locationList:
                        location['staffLocation_id__logo'] = image_path(location['staffLocation_id__logo'])
                    locationDict['staffPermission'] = locationList

                if permissionCheck['to_manageUser'] and not (permissionCheck['to_manageRooms'] or permissionCheck['is_superuser']):
                    locationList = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('userLocation_id__id', 'userLocation_id__name', 'userLocation_id__address', 'userLocation_id__logo')
                    locationList = list(locationList)
                    for location in locationList:
                        location['userLocation_id__logo'] = image_path(location['userLocation_id__logo'])
                    locationDict['UserPermission'] = locationList

                if permissionCheck['to_manageRooms'] and not (permissionCheck['to_manageUser'] or permissionCheck['is_superuser']):
                    locationList = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('roomLocation_id__id', 'roomLocation_id__name', 'roomLocation_id__address', 'roomLocation_id__logo')
                    locationList = list(locationList)
                    for location in locationList:
                        location['roomLocation_id__logo'] = image_path(location['roomLocation_id__logo'])
                    locationDict['RoomsPermission'] = locationList

                if permissionCheck['to_manageRooms'] and permissionCheck['to_manageUser']:
                    locationList1 = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('roomLocation_id__id', 'roomLocation_id__name', 'roomLocation_id__address', 'roomLocation_id__logo')
                    locationList1 = list(locationList1)
                    

                    for location in locationList1:
                        location['roomLocation_id__logo'] = image_path(location['roomLocation_id__logo'])
                    locationDict['RoomsPermission'] = locationList1

                    locationList2 = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('userLocation_id__id', 'userLocation_id__name', 'userLocation_id__address', 'userLocation_id__logo')
                    locationList2 = list(locationList2)
                    
                    for location in locationList2:
                        location["userLocation_id__logo"] = image_path(location["userLocation_id__logo"])
                    locationDict['UserPermission'] = locationList2
                

                return success_response("success", locationDict)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


""" Room Types list """
class Room_type_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        data = []
        try: 
            if request.user.is_superuser:
                locations = Location.objects.filter(associated_company=request.user.associated_company.id).values_list('id')

                rooms = Room_type.objects.filter(location_id__in=locations)
                serializer = Types_list_serializer(rooms, many=True)
                data = serializer.data
                return success_response("success", data)
            else:
                location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values_list('roomLocation_id')
                
                # for room in location:
                rooms = Room_type.objects.filter(location_id__in = location)
                print(rooms)
                serializer = Types_list_serializer(rooms, many=True)
                data = serializer.data
                return success_response("success", data)
                

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
class LocationVisitType_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        data = []
        try: 
            # location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values('roomLocation_id')
            # for room in location:
            rooms = Room_type.objects.filter(location_id = pk)
            serializer = Types_list_serializer(rooms, many=True)
            data = serializer.data
            return success_response("success", data)
                

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Rooms list """
class Rooms_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        data = []
        try:
            if request.user.is_superuser:
                locations = Location.objects.filter(associated_company=request.user.associated_company.id).values_list('id')
                roomsList = Rooms.objects.filter(location_id__in=locations)
                serializer = Rooms_list_serializer(roomsList, many=True)
                data = serializer.data
                return success_response("success", data)
            #get assigned location id of admin
            else:
                permissionCheck = HandlePermissions.objects.filter(user_id=request.user.id).values('permissionName')[0]
                if  permissionCheck['permissionName'] == "staff":
                    location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values_list('staffLocation', flat=True)
                    rooms = Rooms.objects.filter(location__in=location)
                    serializer = Rooms_list_serializer(rooms, many=True)
                    data = serializer.data

                    return success_response("success", data)
                elif permissionCheck['permissionName'] in ["roomAccess", "UserRoomAccess", "userAccess"]:
                    if permissionCheck['permissionName']=="roomAccess" or permissionCheck['permissionName']=="UserRoomAccess":
                        RooomLocation = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values_list('roomLocation', flat=True)
                        rooms = Rooms.objects.filter(location__in=RooomLocation)
                        serializer = Rooms_list_serializer(rooms, many=True)
                        data = serializer.data
                        
                        return success_response("success", data)
                    if permissionCheck['permissionName']=="userAccess":
                        UserLocation = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values_list('userLocation', flat=True)
                        rooms = Rooms.objects.filter(location__in=UserLocation)
                        serializer = Rooms_list_serializer(rooms, many=True)
                        data = serializer.data
                        
                        return success_response("success", data)

                    
                else:
                    print('here')

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            

""" Login for all roles """
class Login_view(APIView):
    
    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if not is_obj_exists(User, {'email':payload['email']}):
                return not_found_response("User does not exists!")

            obj = get_object_or_404(User, email=payload['email'])
            if not obj.is_active:
                return bad_response("You do not have access as your account is disabled. Please contact your administrator for details.")
            if not obj.password:
                return bad_response("Password is not valid.")
            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)

            if obj.is_login:
                return bad_response("User is already logged in")
            if obj.is_superuser and not obj.associated_company:
                if obj.associated_company == None:
                    data.update(access_token=token, role="superadmin", name=obj.name, email=obj.email, mobile=obj.mobile, id=obj.id, associated_company_name='null')

            elif obj.is_superuser and obj.associated_company:
                data.update(access_token=token, role="client", name=obj.name, email=obj.email, mobile=obj.mobile, associated_company=obj.associated_company.id, id=obj.id, associated_company_name=obj.associated_company.name, logo=image_path(obj.associated_company.logo))
                
            else:
                role = ""
                checkPerm =  HandlePermissions.objects.filter(user_id=obj.id).values()[0]
                if checkPerm["to_manageUser"] or not checkPerm["to_manageRooms"]:
                    role = "userAccess"
                if checkPerm["to_manageRooms"] or not checkPerm["to_manageUser"]:
                    role = "roomAccess"
                if checkPerm["to_manageRooms"] and checkPerm["to_manageUser"]:
                    role = "UserRoomAccess"
                if checkPerm["permissionName"] == "staff":
                    role = "staff"
                data.update(access_token=token, role=role, name=obj.name, email=obj.email, mobile=obj.mobile, associated_company=obj.associated_company.id, id=obj.id, associated_company_name=obj.associated_company.name, logo=image_path(obj.associated_company.logo))
            if UserLoginUppdate.objects.filter(user=obj.id).values().exists():
                updateLogin = UserLoginUppdate.objects.filter(user=obj.id).update(login_update= timezone.now())
            
                updateLoginSerializer = UserLoginUppdate.objects.filter(user=obj.id).values('login_update')[0]
                print(updateLoginSerializer)
                data['login_update'] = updateLoginSerializer['login_update']

            else:
                serializer = Create_LoginStatusSerializer(data={'user': obj.id, 'login_update': timezone.now()})
                if serializer.is_valid():
                    login_updateSerializer = serializer.save()
                    data['login_update'] = login_updateSerializer.login_update
            User.objects.filter(id=obj.id).update(is_login=True)
            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


class Profile_view(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:            
            if not is_obj_exists(User, {'id':request.user.id}):
                return not_found_response("User does not exists!")
            obj = User.objects.get(id=request.user.id)
            serializer = Profile_serializer(request.user)
            return success_response("success", serializer.data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
          

""" Send link to with username to set password """
class Send_reset_password_link_view(APIView):

    def post(self, request):
        try:
            email = request.data.get('email')
            if not email or str(email).strip() == '':
                return bad_response("Email is required")
            if not is_obj_exists(User, {'email':email}):
                return not_found_response("User does not exists!")
            
            #get user
            obj = get_object_or_404(User, email=email)
            if obj:
                encoded_id = encode_(obj.id)
                if settings.HOST == "LOCAL":
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                else:
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                response = send_reset_password_link(obj.username, email, link) 
                update_model_obj(User, {'email':email}, {'updated_at':current_datetime()})
                if response['status'] == 400:
                    return bad_response(response['message'])
            return success_response("success")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


""" Reset Password """
class Reset_password_view(APIView):

    def post(self, request):
        try:
            encoded_id = request.data.get('user_id')
            password = request.data.get('password')

            if not encoded_id or str(encoded_id).strip() == '':
                return bad_response("user id is required")
            if not password or str(password).strip() == '':
                return bad_response("password is required")
            
            #decoding user id
            decoded_id = decode_(encoded_id)
            print(decoded_id, '===')
            if not is_obj_exists(User, {'id':decoded_id}):
                return not_found_response("User does not exists!")
            
            #checking link expiry
            obj = get_object_or_404(User, id=decoded_id)
            if is_token_expired(obj.updated_at):
                return bad_response("Link to reset your password has been expired. For assistance, please contact the administrator.")
            
            #set password
            obj.set_password(password)
            obj.save()            
            return success_response("Password updated succesfully!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Update Room """
class Update_room_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            if not is_obj_exists(Rooms, {'id':id}):
                return not_found_response("Room does not exists!")
            
            #checking is user is superadmin
            if request.user.role.name != "superadmin" and request.user.role.name != "admin":
                return bad_response("You don't have Permission to create new location.")
                       
            if 'location_id' in request.data and 'type_id' in request.data and is_obj_exists(Rooms, {'location_id':request.data['location_id'], 'type_id':request.data['type_id']}):
                return bad_response("Room type already exists for this location.")
            
            obj = Rooms.objects.get(id=id)        
            serializer = Update_room_serializer(obj, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()                
                return success_response("success", serializer.data)
            for k, v in serializer.errors.items():
                return bad_response(message=str(v[0]))        
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Disable User """
class Disable_user_view(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            if not is_obj_exists(User, {'id':id}):
                return not_found_response("User does not exists!")
            User.objects.filter(id=id).update(is_active=False)
            return success_response("User disabled successfully.")               
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Enable User """
class Enable_user_view(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            if not is_obj_exists(User, {'id':id}):
                return not_found_response("User does not exists!")
            User.objects.filter(id=id).update(is_active=True)
            return success_response("User enabled successfully.")               
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

class Assign_patient_view(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ["queue", "room_id", "type_id", "username_required"]
            payload = request.data
            patient_name = request.data.get('patient_name')
            status_Check = PatientsRooms.objects.filter(room_id=payload['room_id']).values('patient_status').last()
            print(status_Check)
            for key in fields:
                if status_Check:
                    if not patient_name and not payload["username_required"]:
                        patient_name = Genrate_id()
                        print(patient_name)
                        # return bad_response("Patient Name is required")

                    
                    if not key in payload or str(payload[key]).strip() == '':
                        return bad_response(key + " is required")
                    print(status_Check['patient_status'])
                    if status_Check['patient_status']:
                        return bad_response("The room is currently assigned.")
            if not patient_name and not payload["username_required"]:
                patient_name = Genrate_id()
            payload['patient_name'] = patient_name
            payload['ref_admin'] = request.user.id
            print(payload)
            serializer = CheckInPatientSerializer(data=payload)
            if serializer.is_valid():
                checkSerializer = serializer.save()
                patientRoom = {}
                patientRoom = {
                    'patient_id': checkSerializer.id,
                    'queue': payload["queue"],
                    'room_id': payload["room_id"],
                    'ref_id': None,
                    'ref_status': None,
                }
                Room_serializer = PatientsRoomSerializer(data=patientRoom)
                if Room_serializer.is_valid():
                    print("yed")
                    Room_serializer.save()
                    newPayload = {}
                    newPayload = {
                        'patient_id': checkSerializer.id,
                        'visitType': payload["type_id"],
                    }
                    nested_serializer = CreateVisitTypeSerializer(data=newPayload)
                    if nested_serializer.is_valid():
                        visitData = nested_serializer.save()
                        data['id_'] = visitData.id
                        Rooms.objects.filter(id=payload['room_id']).update(status=1)
                        return success_response("success", data)
            else:
                print("NOT VALID =================================================================")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class createQueueView(APIView):

    def post(self, request):
        try:
            fields = ['name', 'location']
            payload = request.data
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")
            serializer = CreateQueue_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class QueuesList_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        data = []
        try:
            if request.user.is_superuser:
                locations = Location.objects.filter(associated_company=request.user.associated_company.id).values_list('id')
                queuesList = Queues.objects.filter(location__in=locations).order_by('name')
                serializer = QueueList_serializer(queuesList, many=True)
                data = serializer.data
                return success_response("success", data)
            else:
                dataCheck =  HandlePermissions.objects.filter(user_id=request.user.id).values()[0]
                if dataCheck['permissionName'] == 'staff':
                    Loca_tionStaff = PermissionsAccessTo.objects.filter(user_id=request.user.id).values_list("staffLocation", flat=True)
                    # for que in Loca_tionStaff:
                    queuesList = Queues.objects.filter(location__in=Loca_tionStaff)
                    serializer = QueueList_serializer(queuesList, many=True)
                    data = serializer.data
                    return success_response("success", data)
                if dataCheck['permissionName'] == 'roomAccess' or dataCheck['permissionName'] == 'UserRoomAccess': 
                    Loca_tionStaff = PermissionsAccessTo.objects.filter(user_id=request.user.id).values("roomLocation")
                    response = []
                    for que in Loca_tionStaff:
                        queuesList = Queues.objects.filter(location=que['roomLocation'])
                        serializer = QueueList_serializer(queuesList, many=True)
                        data = serializer.data
                        response.extend(data)
                    return success_response("success", response)
                else:
                    return bad_response("You are not allowed.")

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class LocationQueueList_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        data = []
        try:
            queuesList = Queues.objects.filter(location = pk)
            serializer = QueueList_serializer(queuesList, many=True)
            data = serializer.data
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


class Test_view(APIView):

    def post(self, request):
        try:
   
            return success_response("success")               
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class QueueRoomList_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        data = []
        try:
            roomsList = Rooms.objects.filter(queue_id=pk)
            serializer = Rooms_list_serializer(roomsList, many=True)
            data = serializer.data
            return success_response("success", data)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class RoomTypesList_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        data = []
        try: 
            rooms = RoomsVisitType.objects.filter(roomId=pk).order_by('visitType__name')
            serializer = RoomTypesList_Serializer(rooms, many=True)
            data = serializer.data
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetStaffsRoomsList_view(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Fetch the user's staff location details
            location_details = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('staffLocation_id').first()
            print(location_details)
            if location_details:
                staff_location_id = location_details['staffLocation_id']
                locationPermissions = Location.objects.filter(id=staff_location_id).values('time_display', 'username_required')[0]
                queue_list = Queues.objects.filter(location=staff_location_id)
                patients_with_visit_types2 = []
                queues_data = []
                for data in queue_list:
                    patients_active = PatientsRooms.objects.filter(queue=data.id).values("id", "queue_id__name"	, "patient_status"	, "patient_id_id"	, "queue_id"	, "room_id", "room_id__name", "ref_id", "ref_status").order_by('created_at')
                    waitingList = WaitingList.objects.filter(queue=data.id, waiting_status=1).values("id","patient_name", "queue",  "visitType__name", "visitType", "ref_id", "ref_status", "ref_id__patientsrooms__room_id_id__name")
                    for patient in patients_active:
                        if patient['patient_status'] == True:
                            patients_details = CheckInPatient.objects.filter(id=patient['patient_id_id']).values('id', 'patient_name')[0]
            
                            visit_types = VisitTypes.objects.filter(patient_id=patient['patient_id_id']).values('visitType__name', 'start_time', 'end_time', 'visitType__color', 'id', 'created_at', 'ref_status', 'visitType__threshold_time', 'visitType')

                            visitTypesStatus = []
                            if WaitingList.objects.filter(ref_id=patient['patient_id_id']).count() > 0:
                                dataWaitingList = WaitingList.objects.filter(ref_id=patient['patient_id_id']).values("id","patient_name", "queue",  "visitType__name", "visitType", "ref_id", "ref_status", "ref_id__patientsrooms__id", "visitType__color", "waiting_status", "queue__name")
                                for dataWait in dataWaitingList:
                                    if dataWait['waiting_status']:
                                        patirntRoom = PatientsRooms.objects.filter(id=dataWait["ref_id__patientsrooms__id"]).values("room_id__name").last()
                                    else:
                                        patirntRoom = PatientsRooms.objects.filter(ref_id=dataWait["ref_id__patientsrooms__id"]).values("room_id__name").last()
                                    visitTypesStatus.append({"status":dataWait['ref_status'], "visitType":dataWait['visitType__name'], "color":dataWait['visitType__color'], "waiting_status":dataWait['waiting_status'], "queue_name":dataWait["queue__name"], "room_name":patirntRoom['room_id__name']})

                            patients_with_visit_types2.append({**patient, **patients_details, 'visit_types': visit_types, "visit_status":visitTypesStatus})
                    queues_data.append({'queue_name': data.name, 'patients': patients_with_visit_types2, 'waiting': waitingList})
                    patients_with_visit_types2 = []
                return Response({'success': True, 'data': queues_data, 'location_Permissions': locationPermissions}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'User has no assigned staff location'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AddVisitType(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        try:
            if CheckInPatient.objects.filter(id=pk).exists():
                fields = ["patient_name","queue", "room_id", "type_id", "ref_id", "ref_status"]
                payload = request.data
                for key in fields:
                    if not key in payload or str(payload[key]).strip() == '':
                        return bad_response(key + " is required")
                    
                chekcPattientStatus = PatientsRooms.objects.filter(patient_id=pk).values().last()
                PatientsvisitTypes = PatientsRooms.objects.filter(id=chekcPattientStatus['id']).values()[0]
                print(PatientsvisitTypes)
                if not chekcPattientStatus['patient_status']:
                    return bad_response("The patient is not longer active.")
                if WaitingList.objects.filter(ref_id=payload['ref_id']).exists():
                    waitingPerson = WaitingList.objects.filter(ref_id=payload['ref_id']).values("queue__name")[0]
                    return bad_response(f"You already have active visit type in {waitingPerson['queue__name']}")
                if chekcPattientStatus['patient_status'] and VisitTypes.objects.filter(patient_id=pk, visitType=payload['type_id']).exists():
                    return bad_response("The type already exists.")
                else:
                    # else:
                    checkLength = VisitTypes.objects.filter(patient_id=pk).values()
                    if checkLength.count() <3:
                        if chekcPattientStatus['queue_id'] == payload['queue'] and PatientsvisitTypes['room_id_id'] == payload['room_id']:
                            newPayload = {}
                            newPayload = {
                                'patient_id': pk,
                                'visitType': payload["type_id"],
                            }
                            VisitTypes.objects.filter(patient_id=pk).update(end_time=datetime.now())
                            nested_serializer = CreateVisitTypeSerializer(data=newPayload)
                            if nested_serializer.is_valid():
                                visitData = nested_serializer.save()

                                return success_response("success", {'idx': visitData.id})
                    else:
                        return bad_response("You can only add 3 Visit types per Appointment.")
            else:
                return bad_response("The room is not longer active.")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class CheckOutRoom_View(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            room_id = request.data.get('room_id')

            if not is_obj_exists(Rooms, {'id':room_id}):
                return not_found_response("Room does not exists!")
            check = Rooms.objects.filter(id=room_id).values('status')[0]
            check2 = PatientsRooms.objects.filter(room_id=room_id, patient_status=1).values('patient_status').last()
            if check['status']:
                Rooms.objects.filter(id=room_id).update(status=0)
            if check2['patient_status']:
                getID = PatientsRooms.objects.filter(room_id=room_id, patient_status=1).values('id', 'ref_id__patient_id', 'patient_id')[0]
                if WaitingList.objects.filter(ref_id=getID['ref_id__patient_id']).exists():
                    visit_type = VisitTypes.objects.filter(patient_id=getID['patient_id']).update(end_time = datetime.now(),patient_id = getID['ref_id__patient_id'])
                
                    WaitingList.objects.filter(ref_id=getID['ref_id__patient_id']).delete()
                else:
                    visit_type = VisitTypes.objects.filter(patient_id=getID['patient_id']).update(end_time = datetime.now())

                PatientsRooms.objects.filter(room_id=room_id).update(patient_status=0)
                return success_response("Check Out Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GenrateLocationLink_View(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['location']
            payload = request.data
            checkRefId = Location.objects.filter(id=payload['location']).values('refID')[0]
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")
            payload['refID'] = Genrate_id()
            Location.objects.filter(id=payload['location']).update(refID=payload['refID'])
            generated_URL = f"{settings.FRONTEND_URL}/auth/appointments-Overview/"+payload['refID']
            return success_response("success", {'URL': generated_URL})
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class GetLocationsRoomList_view(APIView):

    def get(self, request, pk):
        try:
            print(pk)
            # Fetch the user's staff location details
            location_details = Location.objects.filter(refID=pk).values('id')[0]
            if location_details['id']:
                staff_location_id = location_details['id']
                # Prefetch related rooms data to optimize queries
                queue_list = Queues.objects.filter(location=staff_location_id)
                patients_with_visit_types2 = []

                queues_data = []
                for data in queue_list:
                    patients_active = PatientsRooms.objects.filter(queue=data.id).values("id", "queue_id__name"	,  "patient_status"	, "patient_id_id"	, "queue_id"	, "room_id", "room_id__name", "ref_id", "ref_status").order_by('created_at')
                    waitingList = WaitingList.objects.filter(queue=data.id, waiting_status=1).values("id","patient_name", "queue", "visitType__name", "visitType", "ref_id", "ref_status", "ref_id__patientsrooms__room_id_id__name")
                    for patient in patients_active:
                        if patient['patient_status'] == True:
                            patients_details = CheckInPatient.objects.filter(id=patient['patient_id_id']).values('id', 'patient_name')[0]
                            # completedORActive = PatientsRooms.objects.filter(ref_id=patient['ref_id']).values()[0]
                            # print(patient)

                            visit_types = VisitTypes.objects.filter(patient_id=patient['patient_id_id']).values('visitType__name', 'start_time', 'end_time', 'visitType__color', 'id', 'created_at', 'ref_status', 'visitType__threshold_time', 'visitType')
                            visitTypesStatus = []
                            if WaitingList.objects.filter(ref_id=patient['patient_id_id']).count() > 0:
                                dataWaitingList = WaitingList.objects.filter(ref_id=patient['patient_id_id']).values("id","patient_name", "queue", "visitType__name", "visitType", "ref_id", "ref_status", "ref_id__patientsrooms__id", "visitType__color", "waiting_status", "queue__name")
                                for dataWait in dataWaitingList:
                                    if dataWait['waiting_status']:
                                        patirntRoom = PatientsRooms.objects.filter(id=dataWait["ref_id__patientsrooms__id"]).values("room_id__name").last()
                                    else:
                                        patirntRoom = PatientsRooms.objects.filter(ref_id=dataWait["ref_id__patientsrooms__id"]).values("room_id__name").last()
                                    visitTypesStatus.append({"status":dataWait['ref_status'], "visitType":dataWait['visitType__name'], "color":dataWait['visitType__color'], "waiting_status":dataWait['waiting_status'], "queue_name":dataWait["queue__name"], "room_name":patirntRoom['room_id__name']})

                            # VisitTypesCompleted = VisitTypes.objects.filter(patient_id=patient['ref_id']).values('visitType__name', 'start_time', 'end_time', 'visitType__color', 'id', 'created_at')
                            patients_with_visit_types2.append({**patient, **patients_details, 'visit_types': visit_types, "visit_status":visitTypesStatus})
                    queues_data.append({'queue_name': data.name, 'patients': patients_with_visit_types2, 'waiting': waitingList})
                    patients_with_visit_types2 = []
                return Response({'success': True, 'data': queues_data}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'User has no assigned staff location'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class getUserDetails_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            userDetail = User.objects.filter(id=pk).values('email', 'is_active', 'is_superuser','mobile', 'name')[0]
            permission = HandlePermissions.objects.filter(user_id=pk).values('permissionName')[0]
            userDetail['permissionName'] = permission['permissionName']
            if userDetail['permissionName'] == 'staff':
                locations = PermissionsAccessTo.objects.filter(user_id=pk).values('staffLocation', 'staffLocation__name')
                userDetail['locations'] = {"StaffLocations":locations}
            elif userDetail['permissionName'] == 'userAccess':
                locations = PermissionsAccessTo.objects.filter(user_id=pk).values('userLocation', 'userLocation__name')
                userDetail['locations'] = {"UserLocations":locations}
            elif userDetail['permissionName'] == 'roomAccess':
                locations = PermissionsAccessTo.objects.filter(user_id=pk).values('roomLocation', 'roomLocation__name')
                userDetail['locations'] = {"RoomLocations":locations}
            elif userDetail['permissionName'] == 'UserRoomAccess':
                UserLocations = PermissionsAccessTo.objects.filter(user_id=pk).values('userLocation', 'userLocation__name')
                RoomLocations = PermissionsAccessTo.objects.filter(user_id=pk).values('roomLocation', 'roomLocation__name')
                userDetail['locations'] = {"UserLocations":UserLocations, "RoomLocations":RoomLocations}
            else:
                return bad_response("Server Issue !")
            return success_response("success", data=userDetail)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class UpdateUserDetails(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            print()
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetLocationDetail_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            getLocation = Location.objects.filter(pk=pk).values()[0]
            getLocation['logo'] = image_path(getLocation['logo'])
            return success_response("success", data=getLocation)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetQueueDetail_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            getQueue = Queues.objects.filter(pk=pk).values()[0]
            return success_response("success", data=getQueue)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetRoomDetail_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            getRoom = Rooms.objects.filter(pk=pk).values()[0]
            visitTypes = RoomsVisitType.objects.filter(roomId= getRoom['id']).values('visitType_id')
            # for data in visitTypes:
            getRoom['type_id'] = [visitTypes]
            return success_response("success", data=getRoom)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetVisitTypeDetail_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            getRoomTypes = Room_type.objects.filter(pk=pk).values('id', 'name', 'color', 'location_id_id__name', 'location_id_id', 'threshold_time', 'additional_visit')[0]
            roomdetails = RoomsVisitType.objects.filter(visitType=pk).values('roomId__name')
            print(roomdetails)
            roomsArray = []
            for room in roomdetails:
                roomsArray.append(room['roomId__name'])
            getRoomTypes['rooms'] = roomsArray
            return success_response("success", data=getRoomTypes)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Update Room Type """
class Update_room_type_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            name = request.data.get('name')
            location = request.data.get('location_id')
            color = request.data.get('color')

            if not is_obj_exists(Room_type, {'id':id}):
                return not_found_response("Room type does not exists!")
            
            obj = Room_type.objects.get(id=id)        
            serializer = Update_room_type_serializer(obj, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()                
                return success_response("success", serializer.data)
            for k, v in serializer.errors.items():
                return bad_response(message=str(v[0]))        
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


""" Update Room Type """
class Update_Queue_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            name = request.data.get('name')
            location = request.data.get('location_id')

            if not is_obj_exists(Queues, {'id':id}):
                return not_found_response("Room type does not exists!")
            
            obj = Queues.objects.get(id=id)        
            serializer = UpdateQueue_serializer(obj, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()                
                return success_response("success", serializer.data)
            for k, v in serializer.errors.items():
                return bad_response(message=str(v[0]))        
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


""" Update Location """
class Update_location_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            if not is_obj_exists(Location, {'id':id}):
                return not_found_response("Location does not exists!")


            obj = Location.objects.get(id=id)
            name = request.data.get('name')
            address = request.data.get('address')
            logo = request.data.get('logo')
            if logo is None or logo == '':
                Location.objects.filter(id=id).update(name=name, address=address)
                return success_response("success")
            else:
                
                serializer = Update_location_serializer(obj, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    data = serializer.data
 
                return success_response("success", data)      
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

""" Update Location """
class UpdateRoom_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            if not is_obj_exists(Rooms, {'id':id}):
                return not_found_response("Room does not exists!")

            
            obj = Rooms.objects.get(id=id)        
            serializer = Update_room_serializer(obj, data=request.data, partial=True)
            if serializer.is_valid():
                room_instance = serializer.save()
                types = request.data.get('type_id')
                RoomsVisitType.objects.filter(roomId =room_instance.id).delete()
                type_ids = request.data.get('type_id')
                if type_ids:
                    for type_id in type_ids:
                        set_new_payload = {'visitType': type_id, 'roomId': room_instance.id}
                        new_serializer = CreateRoomVisitTypes_serializer(data=set_new_payload)
                        if new_serializer.is_valid():
                            new_serializer.save()
                    return success_response("success", data)
                else:
                        return success_response("success", data)
            for k, v in serializer.errors.items():
                return bad_response(message=str(v[0]))        
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


""" Update User """
class Update_user_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            # Check if the user with the provided ID exists
            user_obj = User.objects.filter(id=id).first()
            if not user_obj:
                return not_found_response("User does not exist!")
            
            # Check if the user's account access is not restricted
            if not user_obj.is_active:
                return bad_response("Your account access has been restricted. For assistance, please contact the administrator.")

            # Extract permissions and locations from request data
            permissions = json.loads(request.data.get('permission'))
            locations = json.loads(request.data.get('locations'))

            # Update user data using serializer
            serializer = Update_user_serializer(user_obj, data=request.data, partial=True)
            if serializer.is_valid():
                user_instance = serializer.save()
                if user_instance.is_superuser:
                    return success_response("User updated successfully !!")
                else:
                    HandlePermissions.objects.filter(user_id=user_instance.id).delete()
                    PermissionsAccessTo.objects.filter(user_id=user_instance.id).delete()
                # Handle permissions based on the provided permission type
                if permissions['permission'] == "superadmin":
                    user_instance.is_superuser = True
                    user_instance.save()
                    return success_response("User updated successfully !!")
                else:
                    superPayload = {
                        'permissionName': permissions['permission'],
                        'user_id': user_instance.id,
                        'is_superuser': False
                    }
                    if permissions['permission'] == "userAccess":
                        superPayload['to_manageUser'] = True
                        superPayload['to_manageRooms'] = False
                    elif permissions['permission'] == "roomAccess":
                        superPayload['to_manageUser'] = False
                        superPayload['to_manageRooms'] = True
                    elif permissions['permission'] == "UserRoomAccess":
                        superPayload['to_manageUser'] = True
                        superPayload['to_manageRooms'] = True
                    elif permissions['permission'] == "staff":
                        superPayload['to_manageUser'] = False
                        superPayload['to_manageRooms'] = False

                    permissionsSub = UpdatePermissionsSerializer(data=superPayload)
                    if permissionsSub.is_valid():
                        permissions_Ins = permissionsSub.save()
                        permissionLocationAccess = {}
                        user_locations = locations['userLocation']
                        room_locations = locations['roomLocation']
                        staff_locations = locations['staffLocation']
                        for user_loc, room_loc, staff_loc in zip_longest(user_locations, room_locations, staff_locations, fillvalue=None):
                            permissionLocationAccess = {'userLocation': user_loc, 'roomLocation': room_loc, 'staffLocation': staff_loc}
                            permissionLocationAccess['user_id'] = user_instance.id  
                            permissionLocationAccess['perm_id'] = permissions_Ins.id
                            addAccess = PermissionsAccessSerializer(data=permissionLocationAccess)
                            if addAccess.is_valid():
                                addAccess.save()
                            permissionLocationAccess = {}

                return success_response("User updated successfully !!")
            else:
                return bad_response(serializer.errors)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e) + " in line " + str(exc_tb.tb_lineno))
 

class DeleteUser_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            print(request.user.id)
            User.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DeleteLocation_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            print(request.user.id)
            Location.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DeleteQueue_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            print(request.user.id)
            Queues.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DeleteRoom_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            print(request.user.id)
            Rooms.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DeleteVisitType_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            print(request.user.id)
            Room_type.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class EditStaffUser_View(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            # Check if the user with the provided ID exists
            user_obj = User.objects.filter(id=id).first()
            if not user_obj:
                return not_found_response("User does not exist!")
            
            # Check if the user's account access is not restricted
            if not user_obj.is_active:
                return bad_response("Your account access has been restricted. For assistance, please contact the administrator.")

            location = request.data.get('location')
            locations = json.loads(location)
            # Update user data using serializer
            serializer = Update_user_serializer(user_obj, data=request.data, partial=True)
            if serializer.is_valid():
                user_instance = serializer.save()
                PermissionsAccessTo.objects.filter(user_id=user_instance.id).delete()

                permission_id = HandlePermissions.objects.filter(user_id=user_instance.id).values('id')[0]
                user_locations = locations['userLocation']
                room_locations = locations['roomLocation']
                staff_locations = locations['staffLocation']
                for user_loc, room_loc, staff_loc in zip_longest(user_locations, room_locations, staff_locations, fillvalue=None):
                    permissionLocationAccess = {'userLocation': user_loc, 'roomLocation': room_loc, 'staffLocation': staff_loc}
                    permissionLocationAccess['user_id'] = user_instance.id  
                    permissionLocationAccess['perm_id'] = permission_id['id']
                    addAccess = PermissionsAccessSerializer(data=permissionLocationAccess)
                    if addAccess.is_valid():
                        addAccess.save()
                    permissionLocationAccess = {}

                return success_response("User updated successfully !!")
            else:
                return bad_response(serializer.errors)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e) + " in line " + str(exc_tb.tb_lineno))
 
class QueueVisitTypes_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            rooms = Rooms.objects.filter(queue_id=pk).values_list('id')
            visitTypes = RoomsVisitType.objects.filter(roomId__in=rooms).values_list('visitType_id')
            listVisitTypes = Room_type.objects.filter(id__in=visitTypes).values()
            return success_response("success", listVisitTypes)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class AssignWaiting_person(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ["patient_name", "queue","visitType", "ref_id", "ref_status"]
            payload = request.data
            if not payload['ref_id']:
                payload['ref_id'] = None
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")
            if VisitTypes.objects.filter(patient_id=payload['ref_id']).count() >= 3:
                return bad_response("You can not add more than 3 visit types for a patient.")
            patientDetials = PatientsRooms.objects.filter(patient_id=payload['ref_id']).values().last()
            serializer = WaitingPatientSerializer(data=payload)
            if WaitingList.objects.filter(ref_id=payload['ref_id']).exists():
                waitingPerson = WaitingList.objects.filter(ref_id=payload['ref_id']).values("queue__name")[0]
                return bad_response(f"You already have active visit type in {waitingPerson['queue__name']}")

            if serializer.is_valid():
                serializer.save()
                VisitTypes.objects.filter(patient_id=payload['ref_id']).update(ref_status=payload['ref_status'])
                PatientsRooms.objects.filter(patient_id=payload['ref_id']).update(ref_status=payload['ref_status'])
                if payload['ref_status'] == 'completed':
                    VisitTypes.objects.filter(patient_id=payload['ref_id']).update(end_time=datetime.now())
                    PatientsRooms.objects.filter(id=patientDetials['id']).update(patient_status=0)
                    Rooms.objects.filter(id=patientDetials['room_id_id']).update(status=0)
                # if payload['ref_status'] == 'active':
                #     VisitTypes.objects.filter(patient_id=payload['ref_id']).update(end_time=datetime.now())

                return success_response("success")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
    
class GetQueueRooms_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            waiting = WaitingList.objects.filter(id=pk).values()[0]
            rooms = Rooms.objects.filter(queue=waiting['queue_id']).values()
            for data in rooms:
                roomVisit = RoomsVisitType.objects.filter(roomId=data['id']).values()
                data['visit_types'] = roomVisit
            return success_response("success", rooms)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
    
class GetQueueVisitTypes_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            queue = Queues.objects.filter(id=pk).values()[0]
            rooms = Rooms.objects.filter(queue=queue['id']).values_list('id')
            roomTypes = RoomsVisitType.objects.filter(roomId__in=rooms).values_list('visitType')
            room_types = Room_type.objects.filter(id__in=roomTypes).values().order_by('name')
            
            print(roomTypes)
            # print(room_types)
            return success_response("success", room_types)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class MovePatientsRoom_View(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['waiting_id', 'room_id', 'ref_id']
            payload = request.data
            print(type(payload['ref_id']))
            # Check if all required fields are present and not empty
            for key in fields:
                if key not in payload or str(payload[key]).strip() == '':
                    return Response({'error': f'{key} is required'}, status=400)
                
            # Retrieve waiting list item
            waiting = WaitingList.objects.filter(id=payload['waiting_id']).values().first()
            if not waiting:
                return Response({'error': 'Waiting list item not found'}, status=404)
            reference_patient = PatientsRooms.objects.filter(patient_id=payload['ref_id']).values().last()
            
            print(reference_patient)
            # Create CheckInPatient record
            new_payload = {'patient_name': waiting['patient_name'], 'ref_admin': request.user.id}
            serializer = CheckInPatientSerializer(data=new_payload)
            if serializer.is_valid():
                checkSerializer = serializer.save()

                # Create PatientsRooms record
                patientRoom = {
                    'patient_id': checkSerializer.id,
                    'queue': waiting['queue_id'],
                    'room_id': payload['room_id'],
                    # 'bookingType': waiting['bookingType'],
                    'ref_id': reference_patient['id'],
                    'ref_status': waiting['ref_status'],
                }
                
                Room_serializer = PatientsRoomSerializer(data=patientRoom)
                if Room_serializer.is_valid():
                    Room_serializer.save()
                    # Create VisitType record
                    newPayload = {
                        'patient_id': checkSerializer.id,
                        'visitType': waiting['visitType_id']
                    }
                    nested_serializer = CreateVisitTypeSerializer(data=newPayload)
                    if nested_serializer.is_valid():
                        visitData = nested_serializer.save()

                        # Update room status and delete waiting list item
                        Rooms.objects.filter(id=payload['room_id']).update(status=1)
                        WaitingList.objects.filter(id=payload['waiting_id']).update(waiting_status=0)

                        if waiting['ref_status'] == 'completed':
                            WaitingList.objects.filter(id=payload['waiting_id']).delete()
                        return Response({'success': 'Patient moved successfully', 'id_': visitData.id}, status=200)
            
            # Return error response if any step fails
            return Response({'error': 'Failed to move patient'}, status=400)

        except Exception as e:
            return Response({'error': str(e)}, status=500)


class GetLocationRoom_view(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            print(pk)
            queues_data = []
            locationPermissions = Location.objects.filter(id=pk).values('time_display', 'username_required')[0]
            queue_list = Queues.objects.filter(location=pk)
            patients_with_visit_types2 = []
            queues_data = []
            for data in queue_list:
                patients_active = PatientsRooms.objects.filter(queue=data.id).values("id", "queue_id__name"	,  "patient_status"	, "patient_id_id"	, "queue_id"	, "room_id", "room_id__name", "ref_id", "ref_status").order_by("created_at")
                waitingList = WaitingList.objects.filter(queue=data.id, waiting_status=1).values("id","patient_name", "queue", "visitType__name", "visitType", "ref_id", "ref_status", "ref_id__patientsrooms__room_id_id__name", "ref_id__ref_admin_id__name")
                for patient in patients_active:
                    if patient['patient_status'] == True:
                        patients_details = CheckInPatient.objects.filter(id=patient['patient_id_id']).values('id', 'patient_name', 'ref_admin__name')[0]
                        # completedORActive = PatientsRooms.objects.filter(ref_id=patient['ref_id']).values()[0]
                        # print(patient)

                        visit_types = VisitTypes.objects.filter(patient_id=patient['patient_id_id']).values('visitType__name', 'start_time', 'end_time', 'visitType__color', 'id', 'created_at', 'ref_status', 'visitType__threshold_time', 'visitType')
                        visitTypesStatus = []
                        if WaitingList.objects.filter(ref_id=patient['patient_id_id']).count() > 0:
                            dataWaitingList = WaitingList.objects.filter(ref_id=patient['patient_id_id']).values("id","patient_name", "queue",  "visitType__name", "visitType", "ref_id", "ref_status", "ref_id__patientsrooms__id", "visitType__color", "waiting_status", "queue__name", "ref_id__ref_admin_id")
                            for dataWait in dataWaitingList:
                                if dataWait['waiting_status']:
                                    patirntRoom = PatientsRooms.objects.filter(id=dataWait["ref_id__patientsrooms__id"]).values("room_id__name").last()
                                else:
                                    patirntRoom = PatientsRooms.objects.filter(ref_id=dataWait["ref_id__patientsrooms__id"]).values("room_id__name").last()
                                visitTypesStatus.append({"status":dataWait['ref_status'], "visitType":dataWait['visitType__name'], "color":dataWait['visitType__color'], "waiting_status":dataWait['waiting_status'], "queue_name":dataWait["queue__name"], "room_name":patirntRoom['room_id__name']})

                        # VisitTypesCompleted = VisitTypes.objects.filter(patient_id=patient['ref_id']).values('visitType__name', 'start_time', 'end_time', 'visitType__color', 'id', 'created_at')
                        patients_with_visit_types2.append({**patient, **patients_details, 'visit_types': visit_types, "visit_status":visitTypesStatus})
                queues_data.append({'queue_name': data.name, 'patients': patients_with_visit_types2, 'waiting': waitingList})
                patients_with_visit_types2 = []
            return Response({'success': True, 'data': queues_data, 'locationPermissions': locationPermissions}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DisableDisplayTime_View(APIView):
    # permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            if not is_obj_exists(Location, {'id':pk}):
                return not_found_response("Location does not exists!")
            Location.objects.filter(id=pk).update(time_display=False)
            return success_response("Location disabled successfully.")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


class EnableDisplayTime_View(APIView):
    # permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            if not is_obj_exists(Location, {'id':pk}):
                return not_found_response("Location does not exists!")
            Location.objects.filter(id=pk).update(time_display=True)
            return success_response("Location enabled successfully.")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


class DisableUserNameRequired_View(APIView):
        def post(self, request, pk):
            try:
                if not is_obj_exists(Location, {'id':pk}):
                    return not_found_response("Location does not exists!")
                Location.objects.filter(id=pk).update(username_required=False)
                return success_response("Location disabled successfully.")
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
class EnableUserNameRequired_View(APIView):
        def post(self, request, pk):
            try:
                if not is_obj_exists(Location, {'id':pk}):
                    return not_found_response("Location does not exists!")
                Location.objects.filter(id=pk).update(username_required=True)
                return success_response("Location enabled successfully.")
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class CheckAdditionalVisit_View(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            status_check = False
            room_id = request.data.get('room_id')
            check = PatientsRooms.objects.filter(room_id=room_id, patient_status=1).values().last()
            visit_types = VisitTypes.objects.filter(patient_id=check['id']).values()
            for data in visit_types:
                status = Room_type.objects.filter(id=data['visitType_id']).values('additional_visit')[0]
                if status['additional_visit']:
                    status_check=True
            return success_response(status_check)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


class GetPatientDetials_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            patient = CheckInPatient.objects.filter(id=pk).values()[0]
            patientDetails = PatientsRooms.objects.filter(patient_id=patient['id']).values('queue_id', 'room_id')[0]
            patient['queue_id'] = patientDetails['queue_id']
            patient['room_id'] = patientDetails['room_id']
            return success_response({"data":patient})
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class SubUserList_view(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        subUsers = SubUser.objects.filter(refUser=request.user.id).values()
        return success_response({"data":subUsers})

class SubUser_view(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        subUsers = SubUser.objects.filter(id=pk).values()[0]
        return success_response({"data":subUsers})
    

class UpdateSubUser_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            subuser_obj = SubUser.objects.filter(id=pk).first()
            if subuser_obj: 
                print('here', request.data)   
                serializer = Update_SubUser_serializer(subuser_obj, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return success_response("Sub User updated successfully !!")
            else:
                return not_found_response("Sub User does not exist!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e) + " in line " + str(exc_tb.tb_lineno))        


class DeleteSubUser_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            print(id)
            SubUser.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

class GetCompanies_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        companies = Companies.objects.filter().values()
        for company in companies:
            company['logo'] = image_path(company['logo'])
        return success_response({"data":companies})

   
class UpdateSuperAdmin_View(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        try:
            user_obj = User.objects.filter(id=request.user.id).first()
            if user_obj: 
                print('here', request.data)   
                serializer = Update_SuperAdmin_serializer(user_obj, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return success_response("Account updated successfully !!")
            else:
                return not_found_response("Account does not exist!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DeleteCompany_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, id):
        try:
            Companies.objects.filter(id=id).delete()
            return success_response("success", "Deleted Successfully !!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

class GetCompanyDetails_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        companies = Companies.objects.filter(id=pk).values()
        for company in companies:
            company['logo'] = image_path(company['logo'])
        return success_response({"data":companies})
    

class getCompanyUsersList_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        companyusers = User.objects.filter(associated_company=pk, is_superuser=True).values('id', 'name', 'email', 'associated_company__name', 'is_login', 'is_active', 'associated_company__is_active').exclude(company_view_user=True)
        # for companies in companyusers:
        return success_response({"data":companyusers})

class getCompanyUserDetails_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        companyusers = User.objects.filter(id=pk).values('id', 'name', 'email')
        return success_response({"data":companyusers})

class UpdateCompanyUser_View(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            user_obj = User.objects.filter(id=pk).first()
            if user_obj: 
                print('here', request.data)   
                serializer = Update_CompanyUser_serializer(user_obj, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return success_response("Updated successfully !")
            else:
                return not_found_response("Account does not exist!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class UpdateCompany_View(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            user_obj = Companies.objects.filter(id=pk).first()
            if user_obj:  
                serializer = Update_Company_serializer(user_obj, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return success_response("Updated successfully !")
            else:
                return not_found_response("Account does not exist!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetLocationALlRooms_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:

            roomsList = Rooms.objects.filter(location_id=pk, status=0)
            serializer = Rooms_list_serializer(roomsList, many=True)
            data = serializer.data
            return success_response("success", data)
    
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class GetLocationsVacantRooms_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            locationID = Location.objects.filter(refID=pk).values('id')[0]
            roomsList = Rooms.objects.filter(location_id=locationID['id'], status=0)
            serializer = Rooms_list_serializer(roomsList, many=True)
            data = serializer.data
            return success_response("success", data)
    
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetStaffLocationALlRooms_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            permissionCheck = HandlePermissions.objects.filter(user_id=request.user.id).values('permissionName')[0]
            if  permissionCheck['permissionName'] == "staff":
                location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values_list('staffLocation', flat=True)
                rooms = Rooms.objects.filter(location__in=location)
                serializer = Rooms_list_serializer(rooms, many=True)
                data = serializer.data
                return success_response("success", data)
    
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class Logout_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            User.objects.filter(id=request.user.id).update(is_login=False)
            return success_response('Logout !')
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class LocationAdminsList_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            data = []
            users = None

            staff_users = PermissionsAccessTo.objects.filter(staffLocation=pk).values_list('user_id', flat=True)
            room_users = PermissionsAccessTo.objects.filter(roomLocation=pk).values_list('user_id', flat=True)
            user_users = PermissionsAccessTo.objects.filter(userLocation=pk).values_list('user_id', flat=True)

            # Combine all user IDs into a single set to avoid duplicates
            all_user_ids = set(staff_users) | set(room_users) | set(user_users)


            # Filter users excluding superusers
            users = User.objects.filter(id__in=all_user_ids).values().reverse()
            super_users = User.objects.filter(is_superuser=True, associated_company=request.user.associated_company).values().exclude(company_view_user=True).reverse()
            for i in super_users:
                if i['is_superuser']:
                    i['permission'] = 'super-admin'
                    data.append(i)
            if not all_user_ids and not super_users:
                return Response({"message": "No users found"}, status=200)
            for i in users:
                if HandlePermissions.objects.filter(user_id = i['id']).exists():
                    permission = HandlePermissions.objects.filter(user_id = i['id']).values('permissionName')[0]
                    locationNames=[]
                    locations = PermissionsAccessTo.objects.filter(user_id = i['id']).values_list('roomLocation__name', 'staffLocation__name', 'userLocation__name')
                    for jL in locations:
                        for j in jL:
                            if j:
                                locationNames.append(j)
                    i['locations'] = locationNames
                    i['permission'] = permission['permissionName']
                    data.append(i)
            return success_response("success", data)

           
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class LocationQueuesList_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            data = []
            queues = Queues.objects.filter(location=pk).order_by('name')
            serializer = QueueList_serializer(queues, many=True)
            data = serializer.data
            return success_response("success", data)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class LocationVisitTypesList_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            data = []
            visittypes = Room_type.objects.filter(location_id=pk).order_by('name')
            serializer = Types_list_serializer(visittypes, many=True)
            data = serializer.data
            return success_response("success", data)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class LocationRoomsList_View(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            data = []
            rooms = Rooms.objects.filter(location=pk).order_by('name')
            serializer = Rooms_list_serializer(rooms, many=True)
            data = serializer.data
            return success_response("success", data)

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class LogOutUser_View(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        try:
            userCheck = User.objects.filter(id=pk).values()[0]
            if userCheck['is_login']:
                User.objects.filter(id=pk).update(is_login=False)
                return success_response("success")
            else:
                return bad_response('User is not logged in.')
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class LogOutDefaultUser_View(APIView):
    
    def post(self, request):
        try:
            pk = request.data.get('id')
            userCheck = User.objects.filter(id=pk).values()[0]
            User.objects.filter(id=pk).update(is_login=False)
            return success_response("success")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class GetLoginInfo(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            userCheck = User.objects.filter(id=request.user.id).values('is_login')[0]
            userLogin = UserLoginUppdate.objects.filter(user=request.user.id).values('login_update')[0]
            print(userLogin)
            return success_response("success", {'login_status':userCheck['is_login'], 'login_update':userLogin['login_update']})
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class ConfirmLogin_view(APIView):
    
    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if not is_obj_exists(User, {'email':payload['email']}):
                return not_found_response("User does not exists!")

            obj = get_object_or_404(User, email=payload['email'])
            if not obj.is_active:
                return bad_response("You do not have access as your account is disabled. Please contact your administrator for details.")
            if not obj.password:
                return bad_response("Password is not valid.")
            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)

            if obj.is_login:
                User.objects.filter(id=obj.id).update(is_login=False)
            if obj.is_superuser and not obj.associated_company:
                data.update(access_token=token, role="superadmin", name=obj.name, email=obj.email, mobile=obj.mobile, id=obj.id)
            elif obj.is_superuser and obj.associated_company:
                print(obj)
                data.update(access_token=token, role="client", name=obj.name, email=obj.email, mobile=obj.mobile, associated_company=obj.associated_company.id, id=obj.id, associated_company_name=obj.associated_company.name, logo=image_path(obj.associated_company.logo))
            else:
                role = ""
                checkPerm =  HandlePermissions.objects.filter(user_id=obj.id).values()[0]
                if checkPerm["to_manageUser"] or not checkPerm["to_manageRooms"]:
                    role = "userAccess"
                if checkPerm["to_manageRooms"] or not checkPerm["to_manageUser"]:
                    role = "roomAccess"
                if checkPerm["to_manageRooms"] and checkPerm["to_manageUser"]:
                    role = "UserRoomAccess"
                if checkPerm["permissionName"] == "staff":
                    role = "staff"
                data.update(access_token=token, role=role, name=obj.name, email=obj.email, mobile=obj.mobile, associated_company=obj.associated_company.id, id=obj.id, associated_company_name=obj.associated_company.name, logo=image_path(obj.associated_company.logo))
            if UserLoginUppdate.objects.filter(user=obj.id).values().exists():
                updateLogin = UserLoginUppdate.objects.filter(user=obj.id).update(login_update= timezone.now())
            
                updateLoginSerializer = UserLoginUppdate.objects.filter(user=obj.id).values('login_update')[0]
                print(updateLoginSerializer)
                data['login_update'] = updateLoginSerializer['login_update']

            else:
                serializer = Create_LoginStatusSerializer(data={'user': obj.id, 'login_update': timezone.now()})
                if serializer.is_valid():
                    login_updateSerializer = serializer.save()
                    data['login_update'] = login_updateSerializer.login_update
            User.objects.filter(id=obj.id).update(is_login=True)
            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DisableCompany_View(APIView):
        def post(self, request, pk):
            try:
                if not is_obj_exists(Companies, {'id':pk}):
                    return not_found_response("Company does not exists!")
                Companies.objects.filter(id=pk).update(is_active=False)
                User.objects.filter(associated_company=pk).update(is_active=False, is_login=False)
                return success_response("Company disabled successfully.")
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
class EnableCompany_View(APIView):
        def post(self, request, pk):
            try:
                if not is_obj_exists(Companies, {'id':pk}):
                    return not_found_response("Company does not exists!")
                Companies.objects.filter(id=pk).update(is_active=True)
                User.objects.filter(associated_company=pk).update(is_active=True)
                return success_response("Company enabled successfully.")
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class DisableCompanyUser_View(APIView):
        def post(self, request, pk):
            try:
                if not is_obj_exists(User, {'id':pk}):
                    return not_found_response("Company User does not exists!")
                checkUser = User.objects.filter(id=pk).values('is_superuser', 'associated_company')[0]
                if checkUser['is_superuser']:
                    User.objects.filter(id=pk).update(is_active=False, is_login=False)
                    User.objects.filter(associated_company=checkUser['associated_company']).update(is_active=False, is_login=False)
                    return success_response("Company User disabled successfully.")
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
class EnableCompanyUser_View(APIView):
        def post(self, request, pk):
            try:
                if not is_obj_exists(User, {'id':pk}):
                    return not_found_response("Company Uer does not exists!")
                checkUser = User.objects.filter(id=pk).values('is_superuser', 'associated_company')[0]
                if checkUser['is_superuser']:                
                    User.objects.filter(id=pk).update(is_active=True)
                    User.objects.filter(associated_company=checkUser['associated_company']).update(is_active=True)
                return success_response("Company User enabled successfully.")
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
class LocationDetails_View(APIView):

    def get(self, request, pk):
        try:
            LocationID = Location.objects.filter(refID=pk).values('name', 'address', 'time_display', 'associated_company_id__name', 'associated_company_id__logo')[0]
            LocationID['logo'] = image_path(LocationID['associated_company_id__logo'])
            return success_response("success", LocationID)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class LoginWithCompnay_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            fields = ['id']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")

            userObj = User.objects.filter(associated_company=payload['id'], company_view_user=True).values('is_active', 'name', 'id', 'is_active', 'email', 'is_login', 'is_superuser', 'associated_company_id', 'associated_company_id__name', 'associated_company_id__logo', 'mobile', 'associated_company_id__name')[0]

            if not userObj['is_active']:
                return bad_response("You do not have access as your account is disabled. Please contact your administrator for details.")

            user = authenticate(email=userObj['email'], password='&^^7!f000234**%77^^')
            token = get_tokens_for_user(user)


            if userObj['is_superuser'] and userObj['associated_company_id']:
                data.update(access_token=token, role="client", name=userObj['name'], email=userObj['email'], mobile=userObj['mobile'], associated_company=userObj['associated_company_id'], id=userObj['id'], associated_company_name=userObj['associated_company_id__name'], logo=image_path(userObj['associated_company_id__logo']))
                
        
            if UserLoginUppdate.objects.filter(user=userObj['id']).values().exists():
                updateLoginSerializer = UserLoginUppdate.objects.filter(user=userObj['id']).values('login_update')[0]
                data['login_update'] = updateLoginSerializer['login_update']

            else:
                serializer = Create_LoginStatusSerializer(data={'user': userObj['id'], 'login_update': timezone.now()})
                if serializer.is_valid():
                    login_updateSerializer = serializer.save()
                    data['login_update'] = login_updateSerializer.login_update
            User.objects.filter(id=userObj['id']).update(is_login=True)
            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class GetLocationsLinkVacantRooms_View(APIView):

    def get(self, request, pk):
        try:
            locationID = Location.objects.filter(refID=pk).values('id')[0]
            roomsList = Rooms.objects.filter(location_id=locationID['id'], status=0)
            serializer = Rooms_list_serializer(roomsList, many=True)
            data = serializer.data
            return success_response("success", data)
    
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class LinkRooms_list_view(APIView):
    
    def get(self, request, pk):
        data = []
        try:
            UserLocation = Location.objects.filter(refID=pk).values('id')[0]
            rooms = Rooms.objects.filter(location=UserLocation['id'])
            serializer = Rooms_list_serializer(rooms, many=True)
            data = serializer.data
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
class DailyReportFor_user(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        data = []
        try:
            today = now().date()
            patients=CheckInPatient.objects.filter(created_at__date=today, ref_admin=pk).values('id', 'created_at', 'patient_name', 'ref_admin_id__name' )
            for i, patient in enumerate(patients):
                details = VisitTypes.objects.filter(patient_id=patient['id']).values('visitType__name', 'visitType__location_id__name', 'patient_id', 'ref_status')
                details_status = PatientsRooms.objects.filter(patient_id=patient['id']).values('patient_status')[0]
                if details:
                    VisitTypesArray = []
                    locationsArray = []
                    for detail in details:
                        for key, dataValue in detail.items():
                            if key == 'visitType__name':
                                VisitTypesArray.append(dataValue)
                            if key == 'visitType__location_id__name':
                                locationsArray.append(dataValue)
                        if len(VisitTypesArray) <= 0:
                            patients.remove(patient)
                        patient['visitTypes'] = VisitTypesArray
                        patient['location'] = locationsArray
                        if details_status['patient_status']:
                            patient['status'] = 'Checked In'
                        else:
                            patient['status'] = 'Checked Out    '
                    data.append(patient)
                else:
                    print(f"Removing patient with ID {patient['id']} because no details were found.")
            countLength = {'total_patients': len(data)}
            return success_response("success", data={'patients': data, 'total_patients': countLength})
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))


class DailyReportRangeFor_user(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        data = []
        try:
            start_date = request.data.get('start_date')
            end_date = request.data.get('end_date')
            user = request.data.get('user')
            print(user)
            patients = CheckInPatient.objects.filter(
                created_at__date__range=(start_date, end_date),
                ref_admin=pk
            ).values('id', 'created_at', 'patient_name', 'ref_admin_id__name')
            for i, patient in enumerate(patients):
                details = VisitTypes.objects.filter(patient_id=patient['id']).values('visitType__name', 'visitType__location_id__name', 'patient_id', 'ref_status')
                details_status = PatientsRooms.objects.filter(patient_id=patient['id']).values('patient_status')[0]
                if details:
                    VisitTypesArray = []
                    locationsArray = []
                    for detail in details:
                        for key, dataValue in detail.items():
                            if key == 'visitType__name':
                                VisitTypesArray.append(dataValue)
                            if key == 'visitType__location_id__name':
                                locationsArray.append(dataValue)
                        if len(VisitTypesArray) <= 0:
                            patients.remove(patient)
                        patient['visitTypes'] = VisitTypesArray
                        patient['location'] = locationsArray
                        if details_status['patient_status']:
                            patient['status'] = 'Checked In'
                        else:
                            patient['status'] = 'Checked Out    '
                    data.append(patient)
                else:
                    print(f"Removing patient with ID {patient['id']} because no details were found.")
            countLength = {'total_patients': len(data)}
            return success_response("success", data={'patients': data, 'total_patients': countLength})
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
class DailyUserReportFor_user(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        data = []
        try:
            user = request.data.get('user')
            patients=CheckInPatient.objects.filter(created_at__date= pk, ref_admin=user).values('id', 'created_at', 'patient_name', 'ref_admin_id__name' )
            for i, patient in enumerate(patients):
                details = VisitTypes.objects.filter(patient_id=patient['id']).values('visitType__name', 'visitType__location_id__name', 'patient_id', 'ref_status')
                details_status = PatientsRooms.objects.filter(patient_id=patient['id']).values('patient_status')[0]
                if details:
                    VisitTypesArray = []
                    locationsArray = []
                    for detail in details:
                        for key, dataValue in detail.items():
                            if key == 'visitType__name':
                                VisitTypesArray.append(dataValue)
                            if key == 'visitType__location_id__name':
                                locationsArray.append(dataValue)
                        if len(VisitTypesArray) <= 0:
                            patients.remove(patient)
                        patient['visitTypes'] = VisitTypesArray
                        patient['location'] = locationsArray
                        if details_status['patient_status']:
                            patient['status'] = 'Checked In'
                        else:
                            patient['status'] = 'Checked Out    '
                    data.append(patient)
                else:
                    print(f"Removing patient with ID {patient['id']} because no details were found.")
            countLength = {'total_patients': len(data)}
            return success_response("success", data={'patients': data, 'total_patients': countLength})
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
class SendDailyReport_ToSuperAdmin(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            fields = ['csvJsonData']
            payload = request.data
            for k in fields:
                if not k in payload or str(payload[k]).strip() == '':
                    return bad_response(k+" is required")
            employee_data = payload['csvJsonData']
            data_file = open('data_file.csv', 'w')
            

            csv_writer = csv.writer(data_file)

            count = 0
            
            for emp in employee_data:
                emp['Patient Name'] = emp['patient_name']
                emp['User'] = emp['ref_admin_id__name']
                emp['Visit Types'] = emp['visitTypes']
                emp['Location'] = emp['location']
                emp['Status'] = emp['status']
                del emp['created_at'], emp['patient_name'], emp['ref_admin_id__name'], emp['visitTypes'], emp['location'], emp['status']
                if count == 0:
                    header = emp.keys()
                    csv_writer.writerow(header)
                    count += 1
            
                csv_writer.writerow(emp.values())
            
            data_file.close()
            csvLink = image_path(data_file.name)
            defaultLogo = image_path('DefaultImage.jpg')
            userSuperAdmin = User.objects.filter(id=request.user.id).values('associated_company', 'username')[0]
            superAdminEmail = User.objects.filter(is_superuser=True, associated_company=userSuperAdmin['associated_company']).values('email')[0]
            response = SendDailyReportLink(userSuperAdmin['username'], superAdminEmail['email'] ,csvLink, defaultLogo)
            if response['status'] == 400:
                return bad_response(response['message'])
            else:
                return success_response("Email is Sent to client successfully!")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
    
