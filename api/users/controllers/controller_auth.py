from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed

from paradigma.objects.classes import DataTransferResultSet

from paradigma.serializers.common import ValidJsonResult, InvalidJsonResult, AuthenticationFailedJsonResult, JsonResult

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.utils import timezone
from rest_framework.serializers import ValidationError,ErrorDetail
from Mails.send import SendMail

from Mails.models import Casillas, Plantillas
# from Clientes.models import Clientes

def Login(username, password, documento=None):
    """
    Obtiene el token de autentificacion a partir de un username/email y password
    """
    try:
        if User.objects.filter(username=username).exists():
            
            obj_user = authenticate(username=username, password=password)
            if obj_user != None:
                # if obj_user.perfil.documento == documento:
                return GenerateToken(obj_user.pk)
                # else:
                #     raise AuthenticationFailed('El documento es incorrecto.', '0000004')
            else:
                raise AuthenticationFailed('La contraseña es incorrecta.', '0000002')
        elif User.objects.filter(email=username).exists():
            username = User.objects.filter(email=username).first().username
            obj_user = authenticate(username=username, password=password)
            if obj_user != None:
                if obj_user.perfil.documento == documento:
                    return GenerateToken(obj_user.pk)
                else:
                    raise AuthenticationFailed('El documento es incorrecto.', '0000004')
            else:
                raise AuthenticationFailed('La contraseña es incorrecta.', '0000003')
        else:
            raise AuthenticationFailed('Los datos ingresados son incorrectos', '0000009')
    except Exception as ex:
        raise AuthenticationFailed('Los datos ingresados son incorrectos', '0000001')

def AuthCheck(token):
    """
    Devuelve si el token existe o expiro
    """
    if token != None:
        try:
            token = Token.objects.get(key=token)
            return token
        except:
            return False
    else:
        return False


def AuthCheckWithToken(token, password):
    """
    Devuelve si el token existe o expiro
    """
    if token != None:
        try:
            token = Token.objects.get(key=token)
            if authenticate(username=token.user.username, password=password) != None:
                return GenerateToken(token.user_id)
            else:
                DeleteToken(token.user_id)
                return False
        except:
            return False
    else:
        return False

def DeleteToken(user_id):
    """
    Eliminar el Token asociado a un usuario (si es que existe).
    """
    try:
        if user_id != None:
            token = Token.objects.filter(user_id=user_id)
            token.delete()
    except:
        pass
    
def GenerateToken(user_id):
    """
    Genera un token nuevo para el user_id
    """
    try:
        if user_id != None:
            user = User.objects.get(id=user_id)
            token, created = Token.objects.get_or_create(user = user)
            return token
    except:
        pass

def FirstLogin(user_id, actual_password, new_password, repeat_new_password, email):
    if user_id != None:
        user = User.objects.get(id=user_id)
        if user.check_password(actual_password):
            user.last_login= timezone.now()
            user.email=email
            user.set_password(new_password)
            user.save()
            return True
        else:
            raise ValidationError({'actual_password': [{"code": "invalid", "detail": 'La contraseña actual no es válida.'}]})
    else:
        return False

def checkEmail(data,id):
    if User.objects.exclude(id=id).filter(email=data['email']).exists():
        raise ValidationError({'email': [{"code": "invalid", "detail": 'Este Email esta en uso'}]})
        
    return data

def SendMailFirstLogin(id,data):

    # cliente = Clientes.objects.get(user=id)
    # data['nombre']= cliente.nombre
    # data['cuit']= cliente.cuit
    data['nombre']= 'nombre'
    data['cuit']= 'cuit'

    if data['email'] != "":
        casilla = Casillas.objects.first()
        plantilla = Plantillas.objects.get(descripcion='FL') #cambiar a siglas significativas
        if((casilla!=None) and (plantilla!=None)):
            SendMail([data['email']], casilla, plantilla, data)
            return True
        else:
            return False