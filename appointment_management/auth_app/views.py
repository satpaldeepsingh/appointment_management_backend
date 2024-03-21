from appointment_management.package import *
from .helper import *

data = {}

################## SuperAdmin ##################
""" Create SuperAdmin """
class Create_superadmin(APIView):

    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            payload['username'] = create_username(payload['email'])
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
        
""" SuperAdmin Login """
class Superadmin_login(APIView):
    
    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if not is_obj_exists(User, {'email':payload['email'], 'is_superadmin':True}):
                return not_found_response("User does not exists!")

            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)
            data.update(access_token=token, role="superadmin")
            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
################## Admin ##################
""" Create Admin with location and assign location to admin """
class Create_admin(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['email','location_id']
            payload = request.data

            #checking is user is superadmin
            if not request.user.is_superadmin:
                return bad_response("You don't have Permission to create new Admin user.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
                
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")
            if not is_obj_exists(Location, {'id':payload['location_id']}):
                return not_found_response("Location does not exists!")
            
            payload['username'] = create_username(payload['email'])            
            # creating admin 
            serializer = Create_admin_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
                data.update(role="admin")           
                
            # assign location to admin
            create_model_obj(Admin_locations, {'user_id':data['id'], 'location_id':payload['location_id']})
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
""" Admin Login """
class Admin_login(APIView):

    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if not is_obj_exists(User, {'email':payload['email'], 'is_admin':True}):
                return not_found_response("User does not exists!")

            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)
            serializer = Superadmin_list_serializer(user)
            data.update(access_token=token, role="admin")
            return success_response("Login successfull", data)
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
                link = settings.BASE_URL+"/reset-password/"+str(encoded_id)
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
        

################## Staff ##################
""" Create Admin's Staff """
class Create_staff(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            payload = request.data
            if not 'email' in payload and str(payload['email']).strip() == '':
                return bad_response("Email is required")            
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")
            
            #checking is user is admin
            if not request.user.is_admin:
                return bad_response("You don't have Permission to create new staff user.")

            payload['username'] = create_username(payload['email'])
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
        
""" Staff Login """
class Staff_login(APIView):

    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if not is_obj_exists(User, {'email':payload['email'], 'is_staff':True}):
                return not_found_response("User does not exists!")

            user = authenticate(email=payload['email'], password=payload['password'])
            if user is None:    
                return bad_response("Password is not valid.")
            token = get_tokens_for_user(user)
            data.update(access_token=token, role="staff")
            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
# ################## Location ##################
""" Create Location """
class Create_location(APIView):
    permission_classes = [IsAuthenticated
                          ]
    def post(self, request):
        try:
            fields = ['name','address']
            payload = request.data
            
            #checking is user is superadmin
            if not request.user.is_superadmin:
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
            return success_response("success", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
             
################## Rooms ##################
""" Create Room """
class Create_room_view(APIView):
    permission_classes = [IsAuthenticated
                          ]
    def post(self, request):
        try:
            fields = ['location_id','name','description']
            payload = request.data
            
            #checking is user is superadmin
            if not request.user.is_admin:
                return bad_response("You don't have Permission to create new room.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
                
            if not is_obj_exists(Location, {'id':payload['location_id']}):
                return not_found_response("Location does not exists!")
            if is_obj_exists(Rooms, {'name':payload['name']}):
                return bad_response("Room already exists!")
            
            #creating room              
            obj = Rooms.objects.create(**payload)  
            payload = {"id": 1, **payload}
            return success_response("success", payload)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
