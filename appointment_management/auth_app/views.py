from appointment_management.package import *
from .helper import *

data = {}

################## Create ##################
""" Create SuperAdmin """
class Create_superadmin(APIView):

    def post(self, request):
        try:       
            data = {}
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)

            payload['role'] = get_role("superadmin")
            payload['username'] = create_username(payload['email'])

            data = Roles.objects.filter(name="superadmin")
            # creating superadmin in DB
            serializer = Create_superadmin_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
                del data['password']
            data.update(role="superadmin")
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
           
""" Create Admin's Staff """
class Create_staff(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name','email','mobile']
            payload = request.data
            
            for k in fields:
                if not k in payload or str(payload[k]).strip() == '':
                    return bad_response(k+" is required")            
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            #checking is user is admin
            if request.user.role.name != "admin":
                return bad_response("You don't have Permission to create new staff user.")

            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)
            payload['role'] = get_role("staff")
            payload['username'] = create_username(payload['email'])
            payload['password'] = "&^^7!f000234**%77^^"

            # creating staff 
            serializer = Create_staff_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
            data.update(role="staff")
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
           
""" Create Admin with location and assign location to admin """
class Create_admin(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['name','email','mobile','location_id']
            payload = request.data

            #checking is user is superadmin
            if request.user.role.name != "superadmin":
                return bad_response("You don't have Permission to create new Admin user.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
                
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")
            if not is_obj_exists(Location, {'id':payload['location_id']}):
                return not_found_response("Location does not exists!")
            
            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)
            payload['role'] = get_role("admin")
            payload['username'] = create_username(payload['email'])            
            payload['password'] = "&^^7!f000234**%77^^"
            # creating admin 
            serializer = Create_admin_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
            data.update(role = "admin")           
                
            # assign location to admin
            create_model_obj(Admin_locations, {'user_id':data['id'], 'location_id':payload['location_id']})

            # #sending email to reset password
            # encoded_id = encode_(data['id'])
            # if settings.HOST == "LOCAL":
            #     link = settings.BASE_URL+"/reset-password/"+str(encoded_id)
            # else:
            #     link = settings.RESET_PASSWORD_LINK+str(encoded_id)
            # print(link)
            # send_reset_password_link( payload['username'],  payload['email'], link)
            # print(encoded_id)
            update_model_obj(User, {'email': payload['email']}, {'updated_at':current_datetime()})
            return success_response("success")
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
""" Create Location """
class Create_location(APIView):
    permission_classes = [IsAuthenticated
                          ]
    def post(self, request):
        try:
            fields = ['name','address','logo']
            payload = request.data
            
            #checking is user is superadmin
            if request.user.role.name != "superadmin":
                return bad_response("You don't have Permission to create new location.")
            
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
            fields = ['type_id','name']
            payload = request.data

            #checking is user is superadmin
            if request.user.role.name != "admin":
                return bad_response("You don't have Permission to create new room.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
                
            if not is_obj_exists(Room_type, {'id':payload['type_id']}):
                return bad_response("Room type does not exists!")
            
            if is_obj_exists(Rooms, {'type_id':payload['type_id']}):
                return bad_response("Room already exists!")
            
            #get location id of admin 
            if not is_obj_exists(Admin_locations, {'user_id':request.user.id}):
                return bad_response("location id is required")
            location = Admin_locations.objects.filter(user_id=request.user.id).values('location_id')[0]

            if 'multipart/form-data' in request.content_type:
                setattr(payload, '_mutable', True)
            payload['location_id'] = location['location_id']

            if not is_obj_exists(Location, {'id':payload['location_id']}):
                return not_found_response("Location does not exists!")
            if is_obj_exists(Rooms, {'name':payload['name'], 'location_id':payload['location_id'], 'type_id':payload['type_id']}):
                return bad_response("Room already exists!")
            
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
            if not name or str(name).strip() == '':
                return bad_response("Please enter name")
            
            #checking is user is superadmin
            if request.user.role.name != "admin":
                return bad_response("You don't have Permission to create new room.")

            if is_obj_exists(Room_type, {'name':name}):
                return bad_response("Room type already exists!")
            
            #creating room type             
            obj = Room_type.objects.create(name=name)  
            data = {"id": 1, "name":name}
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
            role_id = get_role("admin")
            objects = User.objects.filter(role_id=role_id)
            serializer = Admin_list_serializer(objects, many=True)
            data = serializer.data
            for x in data:
                location_data = Admin_locations.objects.get(user_id=x['id'])
                x.update(location=location_data.location.name,  logo=image_path(location_data.location.logo))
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
            if request.user.role.name != "admin" and request.user.role.name != "superadmin":
                return bad_response("You don't have permission to view rooms list.")       
            staff = User.objects.filter(role_id__name="staff")
            serializer = Staff_list_serializer(staff, many=True)
            return success_response("success", serializer.data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
""" Location list """
class Location_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            data = Location.objects.all().values('id','name','address','logo')
            for x in data:
                x['logo'] = image_path(x['logo'])
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
            
""" Room Types list """
class Room_type_list_view(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        data = []
        try:
            if request.user.role.name != "admin":
                return bad_response("You don't have permission to view rooms list.")       
            data = Room_type.objects.all().values()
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
            if request.user.role.name != "admin":
                return bad_response("You don't have permission to view rooms list.")       

            #get assigned location id of admin
            location = Admin_locations.objects.filter(user_id=request.user.id).values('location_id')

            if location:
                rooms = Rooms.objects.filter(location_id = location[0]['location_id'])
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
            if not obj.password:
                return bad_response("Password is not valid.")
            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)
            data.update(access_token=token, role=str(obj.role))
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
        
################## Patient ##################
""" Patient Checkin """
class Patient_checkin_view(APIView):

    def post(self, request):
        try:
            return success_response("success")               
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