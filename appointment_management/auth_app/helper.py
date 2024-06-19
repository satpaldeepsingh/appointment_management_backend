from rest_framework_simplejwt.tokens import RefreshToken
import re
import smtplib
from email.message import EmailMessage
from django.core.mail import EmailMultiAlternatives, message
from django.template.loader import render_to_string
from django.conf import settings
import base64
import os
import sys
from appointment_management.response import *
from appointment_management.helper import *
from datetime import timedelta
from django.shortcuts import get_object_or_404
from .models import *
from django.db.models import F, Value
from django.db.models.functions import Concat
import uuid 

""" Create or get role """
def get_role(role):
    try:
        if Roles.objects.filter(name=role).exists():
            obj = Roles.objects.filter(name=role).values('id')[0]
            return obj['id']
        else:
            obj = Roles.objects.create(name=role)
            return obj.id
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        print(str(e)+" in line "+str(exc_tb.tb_lineno))
        return error_message(str(e)+" in line "+str(exc_tb.tb_lineno))

    
""" generate token """
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)

""" create username """
def create_username(email):
    username = str(re.split('@', email)[0]).lower().strip()
    return username
    
""" encode value """
def encode_(value):
    value = str(value)
    encoded_bytes = base64.b64encode(value.encode('utf-8'))
    value = encoded_bytes.decode('utf-8')
    return value

""" decode value"""
def decode_(value):
    value = str(value)
    print(value)
    decoded_bytes = base64.b64decode(value)
    value = decoded_bytes.decode('utf-8')
    return value
    
""" checking expiry time """
def is_token_expired(created_time):
    expire_time = created_time+settings.RESET_PASSWORD_TOKEN_EXPIRED
    return expire_time < current_datetime()

def image_path(image):
    if image:
        return settings.IMAGE_BASE_URL+str(image)
    return None

def image_concat(value):
    return Concat(Value(settings.IMAGE_BASE_URL), value)

""" sending email with credentials """
def send_email(html_content, msg):
    try:
        html_content = html_content
        msg = msg
        msg.attach_alternative(html_content, 'text/html')
        msg.send()
        server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT)
        server.starttls()
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        server.quit()
        return success_message()
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        return error_message(str(e)+" in line "+str(exc_tb.tb_lineno))

""" send reset password link """
def send_reset_password_link(username, email, link):
    try:
        if settings.SEND_EMAIL == True:
            html_content = render_to_string('reset_password.html',{'link':link, 'username':username})
            msg = EmailMultiAlternatives(
                subject = 'Set Your Password',
                body = 'Click on the following link to set your password',
                from_email = settings.EMAIL_HOST_USER,
                to = [email],
            )
            response = send_email(html_content, msg)
            return response
        return success_message()
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        return error_message(str(e)+" in line "+str(exc_tb.tb_lineno))


def SendDailyReportLink(username, email, link):
    try:
        if settings.SEND_EMAIL == True:
            html_content = render_to_string('senddetailsLink.html',{'link':link, 'username':username})
            # html_content = f"<a href={link} >Test</a>"
            msg = EmailMultiAlternatives(
                subject = 'Daily Report',
                body = 'Daily Report of the admin.',
                from_email = settings.EMAIL_HOST_USER,
                to = [email],
            )
            response = send_email(html_content, msg)
            return response
        return success_message()
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        return error_message(str(e)+" in line "+str(exc_tb.tb_lineno))

def Genrate_id():
    ID = uuid.uuid4()
    return str(ID)[:8] 