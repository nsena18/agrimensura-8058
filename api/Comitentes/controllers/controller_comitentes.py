from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_comitentes import Exists
from ..serializers import ComitentesSerializer, ComitentesCtaCteSerializer

from ..models import Comitentes

from django.db.models import F, Value, OuterRef, Subquery, Sum, FloatField, Case, When, Q
from django.db.models.functions import Concat, Coalesce

from rest_framework.serializers import ValidationError, ErrorDetail

from Mails.models import Casillas, Plantillas, ConfiguracionMail
from Mails.send import SendMail

from CuentasCorrientes.models import CuentasCorrientes

from users.models import User, Perfil
from django.db import transaction

# Lista los comitentes (apellido_nombre)
def List(dto_drml, user):
    db_query = Comitentes.objects.annotate(apellido_nombre = Concat(F('apellido'), Value(' '), F('nombre')))
    
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = ComitentesSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

# Lista los comitentes con el total en cuenta corriente (totalCtaCte)
def ListCtaCte(dto_drml, user):
    sq_ctacte = CuentasCorrientes.objects.filter(comitente_id=OuterRef('pk')).values('comitente_id').annotate(
        total=Sum(
            Case(
                When(tipo=0, then=F('importe')),
                default=-1 * F('importe'), 
                output_field=FloatField()  
            )
        )
    ).values('total')
    
    db_query = Comitentes.objects.annotate(
        apellido_nombre=Concat(
            F('apellido'), Value(' '), F('nombre')
        ),
        totalCtaCte=Coalesce(
            Subquery(sq_ctacte[:1]), 
            Value(0, output_field=FloatField())
        )
    )
    
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = ComitentesCtaCteSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)


def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = Comitentes.objects.get(id=id)
        serializer = ComitentesSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
# def Create(data):
#     obj = Comitentes(**data)
#     obj.full_clean()
#     obj.save()
#     return Get(obj.id)

# Crea un comitente con su usuario relacionado. (el usuario y contraseña sera nombre + apellido + numero de repeticiones del usuario)
def Create(data):
    # valida que el email no este registrado
    if(data['email']!='' and ((User.objects.filter(email=data['email']).count()>0) or (Comitentes.objects.filter(email=data['email']).count()>0))):
        raise ValidationError({'email': [ErrorDetail('El email ya se encuentra registrado','invalid'),]})
    else:
        with transaction.atomic():
            # Asigno el nombre de usuario y contraseña
            userPass = (data['nombre']+data['apellido']).replace(' ','')
            count = 1
            while User.objects.filter(username=userPass).exists():
                userPass = (data['nombre']+data['apellido']+str(count)).replace(' ','')
                count += 1

            # Se crea el usuario
            objUser = User()
            objUser.last_name = data['nombre']
            objUser.first_name = data['apellido']
            objUser.email = data['email']
            objUser.username = userPass
            objUser.set_password(userPass)
            objUser.is_staff = False
            objUser.save()

            # Se crea el perfil del usuario
            objPerfil = Perfil()
            objPerfil.user = objUser
            objPerfil.documento = data['documento']
            objPerfil.save()

            # Se crea el comitente
            objComitente = Comitentes(**data)
            objComitente.user_id = objUser.pk
            objComitente.confirmacion = True
            objComitente.debaja = False

            objComitente.full_clean()
            objComitente.save()

            data['userPass'] = userPass

            # Se envia mail de registro 
            SendMailRegistro(data)
            
            # Devuelve el objeto del comitente y el nombre de usuario y contraseña 
            return {'comitente': Get(objComitente.id), 'usuario': userPass}


def Edit(id, data):
    if Exists(id):
        if(data['email']!='' and ((Comitentes.objects.filter(Q(user__email=data['email']) & ~Q(id=id)).count()>0) or (Comitentes.objects.filter(Q(email=data['email']) & ~Q(id=id)).count()>0))):
           raise ValidationError({'email': [ErrorDetail('El email ya se encuentra registrado','invalid'),]})
        else: 
            obj = Comitentes.objects.get(id=id)
            mailAnt = obj.email
            
            for field, value in data.items():
                setattr(obj, field, value)
            obj.full_clean()
            obj.save()

            # Si se modifica el mail en el comitente, se modifica tambien en el usuario relacionado
            if(mailAnt!=data['email']): 
                user = User.objects.get(id=obj.user_id)
                user.email = data['email']
                user.save()

            return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        Comitentes.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)


# Crea un Usuario y un Comitente con los datos del registro y envia un mail de confirmación
def CreateUserComitente(data):
    if(data['email']!='' and ((User.objects.filter(email=data['email']).count()>0) or (Comitentes.objects.filter(email=data['email']).count()>0))):
        raise ValidationError({'email': [ErrorDetail('El email ya se encuentra registrado','invalid'),]})
    else:
        with transaction.atomic():
            objUser = User()
            objUser.last_name = data['last_name']
            objUser.first_name = data['first_name']
            objUser.email = data['email']
            objUser.username = data['username']
            objUser.set_password(data['password'])
            objUser.is_staff = False
            objUser.save()

            objPerfil = Perfil()
            objPerfil.user = objUser
            objPerfil.documento = data['dni']
            objPerfil.save()

            objComitente = Comitentes()
            objComitente.user_id = objUser.pk
            objComitente.nombre = data['first_name']
            objComitente.apellido = data['last_name']
            objComitente.documento = data['dni']
            objComitente.telefono = ''
            objComitente.direccion = ''
            objComitente.email = data['email']
            objComitente.confirmacion = False
            objComitente.debaja = False

            objComitente.full_clean()
            objComitente.save()

            SendMailRegistro(data)

            return Get(objComitente.id)
        # return True

# Cambia el estado confirmacion a true para un comitente y envia mail al comitente
def Confirmacion(id):
    if Exists(id):
        obj = Comitentes.objects.get(id=id)
        obj.confirmacion = True
        obj.save()

        SendMailConfirmacion(obj)

        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

# (RUA - RegistroUsuario) Envia mail de registro de usuario, si RUA esta activo se envia mail al administrador (emailRUA),
# si RegistroUsuario esta activo se envia mail al comitente registrado.
def SendMailRegistro(data, mensaje=''):
    config = ConfiguracionMail.objects.get(id=1)

    # Envia mail al administrador
    if ((config.emailRUA!="") and (config.casilla!=None) and (config.plantillaRUA!=None) and (config.activeRUA==True)):
        try:
            SendMail([config.emailRUA], config.casilla, config.plantillaRUA, data, mensaje, '')
        except:
            print('-')

    # Envia mail al comitente
    if ((data['email']!="") and (config.casilla!=None) and (config.plantillaRegistroUsuario!=None) and (config.activeRegistroUsuario==True)):
        casilla = config.casilla
        plantilla = config.plantillaRegistroUsuario

        if((casilla!=None) and (plantilla!=None)):
            SendMail([data['email']], casilla, plantilla, data, mensaje, '')
            return True
        else:
            return False
    else:
        return False

# (CC) Envia mail al confirmar un comitente
def SendMailConfirmacion(data, mensaje=''):
    config = ConfiguracionMail.objects.get(id=1)
    if ((data.email!="") and (config.casilla!=None) and (config.plantillaCC!=None) and (config.activeCC==True)):
        casilla = config.casilla
        plantilla = config.plantillaCC

        if((casilla!=None) and (plantilla!=None)):
            SendMail([data.email], casilla, plantilla, data, mensaje, '')
            return True
        else:
            return False
    else:
        return False

# Devuelve los datos del comitente relacionados al usuario logueado
def GetComitenteUsuario(idUser, fields = [], depth = 1):
    if(Comitentes.objects.filter(user_id=idUser).exists()):
        obj = Comitentes.objects.get(user_id=idUser)
        serializer = ComitentesSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        return False

# Copia los emails de los usuarios a los comitentes relacionados
def CompletarEmailAComitentes():
    usuarios = User.objects
    for u in usuarios.values():
        if(Comitentes.objects.filter(user_id=u['id']).exists()):
            comitente = Comitentes.objects.get(user_id=u['id'])
            comitente.email = u['email']
            comitente.save()