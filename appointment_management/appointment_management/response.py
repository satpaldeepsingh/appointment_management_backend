
from rest_framework.response import Response
from rest_framework import status

def success_response(message, data=None):
    if not data and 'list' in str(type(data)).lower():
        return Response({'status':status.HTTP_200_OK, 'message':message, 'data':[]})
    if data:
        return Response({'status':status.HTTP_200_OK, 'message':message, 'data':data})
    else:
        return Response({'status':status.HTTP_200_OK, 'message':message})
    
def bad_response(message, data=None):
    return Response({'status':status.HTTP_400_BAD_REQUEST, 'message':message})

def not_found_response(message, data=None):
    return Response({'status':status.HTTP_404_NOT_FOUND, 'message':message})

def error_message(message):
    return {'status':status.HTTP_400_BAD_REQUEST, 'message':message}

def success_message():
    return {'status':status.HTTP_200_OK, 'message':"success"}