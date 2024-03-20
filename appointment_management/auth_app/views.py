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
            fields = ['email','password','name','address']
            payload = request.data

            #checking is user is superadmin
            if not request.user.is_superadmin:
                return bad_response("You don't have Permission to create new Admin user.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
                if key == "email" and is_obj_exists(User, {'email':payload['email']}):
                    return bad_response("Email already exists!")
                if key == "name" and is_obj_exists(Location, {'name':payload['name']}):
                    return bad_response("Location already exists!")
            
            # creating admin 
            serializer = Create_admin_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
                del data['password']
                data.update(role="admin")           
                
            # creating location
            location_obj = create_model_obj(Location, {'name':payload['name'], 'address':payload['address']})
            data.update(location_id = location_obj.id, name=payload['name'], address=payload['address'])
            
            # assign location to admin
            create_model_obj(Admin_locations, {'user_id':data['id'], 'location_id':data['location_id']})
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
            data.update(access_toke=token, role="admin")
            return success_response("Login successfull", data)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
################## Staff ##################
""" Create Admin's Staff """
class Create_staff(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            fields = ['email','password']
            payload = request.data
            
            #checking is user is admin
            if not request.user.is_admin:
                return bad_response("You don't have Permission to create new staff user.")
            
            for key in fields:
                if not key in payload or str(payload[key]).strip() == '':
                    return bad_response(key+" is required")
            if is_obj_exists(User, {'email':payload['email']}):
                return bad_response("Email already exists!")

            # creating staff 
            serializer = Create_staff_serializer(data=payload)
            if serializer.is_valid():
                serializer.save()
                data = serializer.data
                del data['password']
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
# """ Create Location """
# class Create_location(APIView):
#     permission_classes = [IsAuthenticated
#                           ]
#     def post(self, request):
#         try:
#             fields = ['name','address']
#             payload = request.data
            
#             #checking is user is superadmin
#             if not request.user.is_superadmin:
#                 return bad_response("You don't have Permission to create new location.")
            
#             for key in fields:
#                 if not key in payload or str(payload[key]).strip() == '':
#                     return bad_response(key+" is required")
#             if is_obj_exists(Location, {'name':payload['name']}):
#                 return bad_response("Location already exists!")

#             # creating location
#             serializer = Create_location_serializer(data=payload)
#             if serializer.is_valid():
#                 serializer.save()
#                 data = serializer.data
#             return success_response("success", data)
#         except Exception as e:
#             exc_type, exc_obj, exc_tb = sys.exc_info()
#             return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
# """ Assign Location To Admin """
# class Assign_location_to_admin(APIView):
#     permission_classes = [IsAuthenticated
#                           ]
#     def post(self, request):
#         try:
#             fields = ['user_id','location_id']
#             payload = request.data
            
#             #checking is user is superadmin
#             if not request.user.is_superadmin:
#                 return bad_response("You don't have Permission to assign location to admin.")
            
#             for key in fields:
#                 if not key in payload or str(payload[key]).strip() == '':
#                     return bad_response(key+" is required")
#                 #user id and location id validation
#                 if key == "user_id" and not is_obj_exists(User, {'id':payload[key]}):
#                     return not_found_response("User does not exists!")
#                 elif key == "user_id" and not is_obj_exists(User, {'id':payload[key], 'is_admin':True}):
#                     return bad_response("You can assign location to admin user only.")
#                 elif key == "location_id" and not is_obj_exists(Location, {'id':payload[key]}):
#                     return not_found_response("Location does not exists!")
            
#             #create object in DB
#             create_model_obj(Admin_locations, {'user_id':payload['user_id'], 'location_id':payload['location_id']})
#             return success_response("success", payload)
#         except Exception as e:
#             exc_type, exc_obj, exc_tb = sys.exc_info()
#             return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
################## Rooms ##################
""" Create Room """
class Create_room(APIView):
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

            #creating room
            Rooms.objects.create(**payload)            
            return success_response("success", payload)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            return bad_response(str(e)+" in line "+str(exc_tb.tb_lineno))
        
