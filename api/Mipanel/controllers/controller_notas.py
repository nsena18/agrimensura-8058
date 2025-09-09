from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_notas import Exists
from ..serializers import NotasSerializer
from ..models import Notas

from django.db.models import F, Value
from django.db.models.functions import Concat
from datetime import datetime, timedelta

from Mails.models import Casillas, Plantillas, ConfiguracionMail
from Mails.send import SendMail

from Comitentes.models import Comitentes
from django.db import transaction

def List(dto_drml, user):
    db_query = Notas.objects #.filter(autor_id=user)
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = NotasSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = Notas.objects.get(id=id)
        serializer = NotasSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data, data_user, enviarMail):
    with transaction.atomic():
        obj = Notas(**data)
        obj.autor = data_user
        obj.full_clean()
        obj.save()

        if(enviarMail==True):
            SendMailCreacionNota(obj, '')

        return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = Notas.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        Notas.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)

def SendMailCreacionNota(obj, mensaje=''):
    serializer = NotasSerializer(obj, fields=[], depth=None)
    objNota = serializer.data

    fecha = datetime.strptime(objNota['fecha'], '%Y-%m-%dT%H:%M:%S.%f')

    objNota['fecha'] = fecha.strftime("%d/%m/%Y")
    config = ConfiguracionMail.objects.get(id=1)
    if((config.casilla!=None) and (config.plantillaCN!=None) and (config.activeCN==True) and (objNota['destinatario']!=None)):
        email = ''
        if(Comitentes.objects.filter(user=objNota['destinatario']['id']).count()>0):
            objComitente = Comitentes.objects.filter(user=objNota['destinatario']['id']).first()
            email = objComitente.email
        else:
            email = objNota['destinatario']['email']
            
        if (email != ""):
            casilla = config.casilla
            plantilla = config.plantillaCN
            SendMail([email], casilla, plantilla, objNota, mensaje)
        else:
            return False