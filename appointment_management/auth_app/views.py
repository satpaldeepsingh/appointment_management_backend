from appointment_management.package import *
from .helper import *
import json
from itertools import zip_longest
data = {}

################## Create ##################
""" Create SuperAdmin """
class Create_superadmin(APIView):

    def post(self, request):
        try:       
            data = {}
            fields = ['email','password', 'name']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)
            payload['username'] = create_username(payload['email'])

            data = Roles.objects.filter(name="superadmin")
            # creating superadmin in DB
            serializer = Create_superadmin_serializer(data=payload)
            if serializer.is_valid():
                user_instance = serializer.save()
                user_instance.is_superuser = True
                user_instance.save()
            return success_response("success")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
           
""" Create Admin's Staff """
class Create_staff(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name','email','mobile', "location_id"]
            payload = request.data
            
            for k in fields:
                if not k in payload or str(payload[k]).strip() == '':
                    return bad_response(k+" is required")            
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            #checking is user is admin
            # if request.user.role.name == "staff":
            #     return bad_response("You don't have Permission to create new staff user.")

            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)

            payload['username'] = create_username(payload['email'])
            payload['password'] = "&^^7!f000234**%77^^"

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
                    permissionLocationAccess['staffLocation'] = payload['location_id']
                    permissionLocationAccess['user_id'] = user_instance.id
                    permissionLocationAccess['perm_id'] = permissions_Ins.id
                    addAccess = PermissionsAccessSerializer(data=permissionLocationAccess)
                    if addAccess.is_valid():
                        addAccess.save()
            # data.update(role="staff")
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
           
""" Create Admin with location and assign location to admin """
class Create_admin(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name', 'email', 'mobile', 'permission', 'locations']
            payload = request.data
            permissions = json.loads(payload['permission'])
            locations = json.loads(payload['locations'])
            # return ''
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")

            if is_obj_exists(User, {'email': payload['email']}):
                return bad_response("Email already exists!")


            payload = request.data.copy()
            payload['username'] = create_username(payload['email'])
            payload['password'] = "&^^7!f000234**%77^^"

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
                    permissionsSub = HandlePermissionsSerializer(data=superPayload)
                    if permissionsSub.is_valid():
                        permissions_Ins = permissionsSub.save()
                        permissionLocationAccess = {}
                        user_locations = locations['userLocation']
                        room_locations = locations['roomLocation']
                        for user_loc, room_loc in zip_longest(user_locations, room_locations, fillvalue=None):
                            permissionLocationAccess = {'userLocation': user_loc, 'roomLocation': room_loc}
                            permissionLocationAccess['user_id'] = user_instance.id  
                            permissionLocationAccess['perm_id'] = permissions_Ins.id
                            addAccess = PermissionsAccessSerializer(data=permissionLocationAccess)
                            if addAccess.is_valid():
                                addAccess.save()
                            permissionLocationAccess = {}

                update_model_obj(User, {'email': payload['email']}, {'updated_at': current_datetime()})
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
            fields = ['name','address','logo']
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
            fields = ['type_id','name', 'location_id']
            payload = request.data

            #checking is user is superadmin
            # if request.user.role.name == "staff":
            #     return bad_response("You don't have Permission to create new room.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
                
            if not is_obj_exists(Room_type, {'id':payload['type_id']}):
                return bad_response("Room type does not exists!")
            
            # if is_obj_exists(Rooms, {'type_id':payload['type_id']}):
            #     return bad_response("Room already exists!")
            
            #get location id of admin 

            # if request.user.role.name == "superadmin":
            #     location = request.data.get("location_id")
            #     payload['location_id'] = location
            # else:
            #     if not is_obj_exists(Admin_locations, {'user_id':request.user.id}):
            #         return bad_response("location id is required")
            #     location = Admin_locations.objects.filter(user_id=request.user.id).values('location_id')[0]


            #     if 'multipart/form-data' in request.content_type:
            #         setattr(payload, '_mutable', True)
            #     payload['location_id'] = location['location_id']

            if not is_obj_exists(Location, {'id':payload['location_id']}):
                return not_found_response("Location does not exists!")
            # if is_obj_exists(Rooms, {'name':payload['name'], 'location_id':payload['location_id'], 'type_id':payload['type_id']}):
            #     return bad_response("Room already exists!")
            
            #creating room              
            obj = Rooms.objects.create(**payload)  
            payload = {"id": 1, **payload}
            return success_response("success", payload)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
""" Create Room Type """
class Room_type_view(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            
            name = request.data.get('name')
            location_id = request.data.get('location_id')
            color = request.data.get('color')
            if not name or str(name).strip() == '':
                return bad_response("Please enter name")

            if is_obj_exists(Location, {'id':location_id}):
                location = Location.objects.get(id=location_id)
            else:
                return bad_response("Location Does not exist !")
            obj = Room_type.objects.create(name=name, location_id=location, color=color)
            data = {"id":1, "name":name}
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
################## Get List ##################
""" Admin list """
class Admin_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            data = []
            objects = User.objects.filter().values().exclude(id=request.user.id).reverse()
            for i in objects:
                if i['is_superuser']:
                    i['permission'] = 'super-admin'
                    data.append(i)

                if HandlePermissions.objects.filter(user_id = i['id']).exists():
                    permission = HandlePermissions.objects.filter(user_id = i['id']).values('permissionName')[0]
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

                processed_ids = set()  # Set to keep track of processed user IDs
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
                data = Location.objects.all().values('id','name','address','logo')
                for x in data:
                    x['logo'] = image_path(x['logo'])
                return success_response("success", data)
            else:
                permissionCheck = HandlePermissions.objects.filter(user_id=request.user.id).values()[0]
                locationDict = {}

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
                print(locationDict)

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
            # if request.user.role.name == "staff":
            #     return bad_response("You don't have permission to view rooms list.")   
            if request.user.is_superuser:
                rooms = Room_type.objects.filter()
                serializer = Types_list_serializer(rooms, many=True)
                data = serializer.data
                return success_response("success", data)
            else:
                location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values('roomLocation_id')
                print(location)
                for room in location:
                    rooms = Room_type.objects.filter(location_id = room['roomLocation_id'])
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
                roomsList = Rooms.objects.filter()
                serializer = Rooms_list_serializer(roomsList, many=True)
                data = serializer.data
                return success_response("success", data)
            #get assigned location id of admin
            else:
                if PermissionsAccessTo.objects.filter(user_id=request.user.id).values("staffLocation"):
                    location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values('staffLocation')
                    for room in location:
                        rooms = Rooms.objects.filter(location_id = room['staffLocation'])
                        serializer = Rooms_list_serializer(rooms, many=True)
                        data = serializer.data
                    return success_response("success", data)
                location = PermissionsAccessTo.objects.filter(user_id_id=request.user.id).values('roomLocation_id')
                for room in location:
                    rooms = Rooms.objects.filter(location_id = room['roomLocation_id'])
                    serializer = Rooms_list_serializer(rooms, many=True)
                    data = serializer.data
                return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
################## Login ##################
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
            print(obj.id)
            if not obj.password:
                return bad_response("Password is not valid.")
            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)
            if obj.is_superuser:
                data.update(access_token=token, role="superadmin")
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
                data.update(access_token=token, role=role)

            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
################## Profile ##################
""" Login for all roles """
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
          
################## Reset Password ##################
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
                    link = settings.BASE_URL+"/reset-password/"+str(encoded_id)
                else:
                    link = settings.RESET_PASSWORD_LINK+str(encoded_id)
                response = send_reset_password_link(obj.username, email, link)    
                print(encoded_id)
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
        
################## Update ##################
""" Update User """
class Update_user_view(APIView):

    def patch(self, request, id):
        try:
            if not is_obj_exists(User, {'id':id}):
                return not_found_response("User does not exists!")
            if is_obj_exists(User, {'id':id, 'is_active':False}):
                return bad_response("Your account access has been restricted. For assistance, please contact the administrator.")    

            obj = User.objects.get(id=id)        
            serializer =  Update_user_serializer(obj, data=request.data, partial=True)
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
            
            #checking is user is superadmin
            if request.user.role.name != "superadmin":
                return bad_response("You don't have Permission to create new location.")
            
            obj = Location.objects.get(id=id)        
            serializer = Update_location_serializer(obj, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
                data['logo'] = image_path(serializer.data['logo'])
                return success_response("success", data)
            for k, v in serializer.errors.items():
                return bad_response(message=str(v[0]))        
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
""" Update Room Type """
class Update_room_type_view(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            name = request.data.get('name')

            if not is_obj_exists(Room_type, {'id':id}):
                return not_found_response("Room type does not exists!")
            
            #checking is user is superadmin
            if request.user.role.name != "superadmin" and request.user.role.name != "admin":
                return bad_response("You don't have Permission to create new location.")
            
            if is_obj_exists(Room_type, {'name':name}):
                return bad_response("Room type already exists!")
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
        
################## Disable and Enable User ##################
""" Disable User """
class Disable_user_view(APIView):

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

    def post(self, request, id):
        try:
            if not is_obj_exists(User, {'id':id}):
                return not_found_response("User does not exists!")
            User.objects.filter(id=id).update(is_active=True)
            return success_response("User enabled successfully.")               
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
################## Assign Patient ##################
class Assign_patient_view(APIView):
    def post(self, request):
        try:
            fields = ['room_id', 'bookingType']
            payload = request.data
            print(request.user)
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")
            locationCheck = PermissionsAccessTo.objects.filter(user_id=request.user.id).values('staffLocation')[0]
            payload['location_id'] = locationCheck['staffLocation']
            payload['patient_id'] = Genrate_id()
            print(payload)
            serializer = AssignPatientSerializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))

class AddVisitType_View(APIView):
    def post (self, request):
        try:
            fields = ['patient_id', 'visitType']
            payload = request.data
            print(request.user)
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key + " is required")
            serializer = CreateVisitTypeSerializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
    
################## Test ##################
class Test_view(APIView):

    def post(self, request):
        try:
   
            return success_response("success")               
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        

def test(request):
    return render(request, 'test.html')