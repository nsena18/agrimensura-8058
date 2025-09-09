import uuid
from datetime import datetime

from Comitentes.models import Comitentes
from django.core.exceptions import (FieldDoesNotExist, ObjectDoesNotExist,
                                    PermissionDenied)
from django.db.models import F, Q, Value
from django.db.models.functions import Concat
from django.utils import timezone
from Mails.models import Casillas, ConfiguracionMail, Plantillas
from Mails.send import SendMail
from paradigma.objects.classes import DataTransferResultSet
from paradigma.utilities import list_reports
from rest_framework.serializers import ErrorDetail, ValidationError

from ..models import Perfil, User
from ..serializers import PerfilSerializer, UserSerializer
from ..services.services_usuarios import Exists


def List(dto_drml, superadmin=False):
    db_query = User.objects

    if not superadmin:
        db_query = db_query.exclude(id=1)
    db_query = db_query.filter(is_staff=True)
    db_query = db_query.annotate(
        apellido_nombre = Concat(F('last_name'), Value(' '), F('first_name')),

    )

    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)

    serialized = UserSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = 1):
    if Exists(id):
        obj = User.objects.get(id=id)
        serializer = UserSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)

def Create(data, perfil_data, grupos_data, permisos_data):
    obj = User(**data)
    obj.set_password(data['password'])
    obj.save()

    perfil = Perfil()
    perfil.user = obj
    perfil.documento = '00000000'
    perfil.save()
    # perfil = Perfil(**perfil_data)
    # perfil.user = obj
    # perfil.save()

    perfil.permisos.set(permisos_data)
    perfil.save()

    perfil.grupos.set(grupos_data)
    perfil.save()

    obj.password = data['password']
    SendMailCreacionUsuario(obj)
    return Get(obj.id)


def SendMailCreacionUsuario(data, mensaje=''):
    config = ConfiguracionMail.objects.get(id=1)
    if ((data.email!="") and (config.casilla!=None) and (config.plantillaCUA!=None) and (config.activeCUA==True)):
        casilla = config.casilla
        plantilla = config.plantillaCUA

        if((casilla!=None) and (plantilla!=None)):
            SendMail([data.email], casilla, plantilla, data, mensaje, '')
            return True
        else:
            return False
    else:
        return False


def Edit(id, data, perfil_data, grupos_data, permisos_data):
    if Exists(id):

        if(User.objects.filter(Q(email=data['email']) & ~Q(id=id)).count()>0):
            raise ValidationError({'email': [ErrorDetail('El email ingresado ya esta en uso'),]})

        obj = User.objects.get(id=id)
        mailAnt = obj.email

        for field, value in data.items():
            if field != 'password':
                setattr(obj, field, value)
        if 'password' in data:
            if data['password'] != None:
                obj.set_password(data['password'])
        obj.save()

        if perfil_data != None:
            for field, value in perfil_data.items():
                setattr(obj.perfil, field, value)
            obj.perfil.save()

        if grupos_data != None:
            obj.perfil.grupos.set(grupos_data)
            obj.perfil.save()

        if permisos_data != None:
            obj.perfil.permisos.set(permisos_data)
            obj.perfil.save()

        # Si se edito el mail lo modifico en el comitente relacionado
        if(Comitentes.objects.filter(user_id=id).exists() and mailAnt!=data['email']):
            objComitente = Comitentes.objects.filter(user_id=id).first()
            objComitente.email = data['email']
            objComitente.save()


        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        if id != 1:
            User.objects.get(id=id).delete()
        else:
            raise PermissionDenied(id)
    else:
        raise ObjectDoesNotExist(id)

def Export(dto_drml):
    db_query = User.objects

    db_query = db_query.annotate(
        apellido_nombre = Concat(F('last_name'), Value(' '), F('first_name'))
    )
    if dto_drml.mode != 3:
        db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    if dto_drml.mode != 3:
        db_query = dto_drml.LimitList(db_query)

    fields = [field['id'] for field in dto_drml.fields]

    serialized = UserSerializer(db_query, many=True, fields=(fields), depth=(dto_drml.depth))

    _data = serialized.data

    for _d in _data:
        for key in _d.keys():
            if key == "date_joined":
                _d[key] = datetime.strptime(_d["date_joined"],'%Y-%m-%dT%H:%M:%S.%f').strftime('%d-%m-%Y')

    print(_data)
    return list_reports.file_default_export(_data,'Usuarios',dto_drml)


def GetPerfilToken(token, fields = [], depth = 1):
    if Perfil.objects.filter(forgottenPass=token).exists():
        objPerfil = Perfil.objects.get(forgottenPass=token)
        objUser = User.objects.get(id=objPerfil.user_id)
        serializer = UserSerializer(objUser, fields=(fields), depth=(depth))
        return serializer.data
    else:
        return False

def RestablecerPassToken(token, user_email, user_id, new_password, repeat_new_password):

    if user_id != None:
        if Perfil.objects.filter(forgottenPass=token).exists():
            objPerfil = Perfil.objects.get(forgottenPass=token)

            if (str(objPerfil.user_id) == user_id):
                user = User.objects.get(id=user_id)
                if (user.email == user_email):
                    user.last_login= timezone.now()
                    user.set_password(new_password)
                    user.save()
                    objPerfil.forgottenPass = None
                    objPerfil.save()
                    return True
                else:
                    raise ValidationError("El email no coincide")
            else:
                return {'perfil': 'El id perfil no coincide con usuario.'}
        else:
            return {'perfil': 'No se encuentra Token en el perfil'}
    else:
        return {'user': 'El usuario es nulo'}


def GenerarTokenForgottenPass(email):
    if User.objects.filter(email=email).exists():

        objUser = User.objects.get(email=email)
        objPerfil = Perfil.objects.get(user_id=objUser.id)
        objPerfil.forgottenPass = str(uuid.uuid4()).replace('-', '')
        objPerfil.save()

        rta = SendMailForgottenPass(objPerfil, email, '', '')
        if (rta):
            #Se envio el mail
            return '1'
        else:
            #Error en la configuracion del mail (casilla y plantilla)
            return '2'
    #serializer = UserSerializer(obj, fields=(fields), depth=(depth))
    else:
        return '3'


def SendMailForgottenPass(perfil, email, mensaje='', tabla=''):
    objPerfil = perfil
    config = ConfiguracionMail.objects.get(id=1)

    if ((email) and (email != "") and (config.casilla!=None) and (config.plantillaForgottenPass!=None) and (config.activeForgottenPass==True)):

        casilla = config.casilla
        plantilla = config.plantillaForgottenPass

        if((casilla!=None) and (plantilla!=None)):
            SendMail([email], casilla, plantilla, objPerfil, mensaje, tabla)
            return True
        else:
            return False
