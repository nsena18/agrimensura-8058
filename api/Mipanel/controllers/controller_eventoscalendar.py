from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_eventoscalendar import Exists
from ..serializers import EventosCalendarSerializer, EventosCalendarSerializerLight, EventosSerializer
from ..models import EventosCalendar

from django.db.models import F, Q, Value, Case, When, CharField
from django.db.models.functions import Concat

from django.db import transaction
from datetime import datetime, timedelta

from Comitentes.models import Comitentes
from users.models import User

from Mails.models import Casillas, Plantillas, ConfiguracionMail
from Mails.send import SendMail

def List(dto_drml):
    db_query = EventosCalendar.objects
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = EventosCalendarSerializerLight(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def ListUsuario(dto_drml, idUsuario):
    db_query = EventosCalendar.objects.filter((Q(visible = '1') & Q(usuario__id = idUsuario)) | (Q(visible='2')))
    db_query = db_query.annotate(
        titulo = F('nombre'),
        backgroundColor = F('tipoEvento__backgroundColor'),
        color = F('tipoEvento__color'),
        tipoEventoNombre = F('tipoEvento__nombre'),
        # visibleNombre = Case(
        #     When(visible=1, then=(Concat('usuario__last_name', Value(', '), 'usuario__first_name'))),
        #     When(visible=2, then=(F('area__nombre'))),
        #     When(visible=3, then=(Value('Empresa'))),
        #     default=Value(None),
        #     output_field=CharField()
        # ),
    )
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = EventosSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))
    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)


def ListUsuarioEncomienda(dto_drml, idUsuario):
    db_query = EventosCalendar.objects.filter((Q(visible = '1') & (Q(usuario__id = idUsuario) | Q(comitentes__user__id = idUsuario))) | (Q(visible='2')) | (Q(encomiendaProfesional__comitente__user_id=idUsuario)))
    db_query = db_query.annotate(
        titulo = F('nombre'),
        backgroundColor = F('tipoEvento__backgroundColor'),
        color = F('tipoEvento__color'),
        tipoEventoNombre = F('tipoEvento__nombre'),
        # visibleNombre = Case(
        #     When(visible=1, then=(Concat('usuario__last_name', Value(', '), 'usuario__first_name'))),
        #     When(visible=2, then=(F('area__nombre'))),
        #     When(visible=3, then=(Value('Empresa'))),
        #     default=Value(None),
        #     output_field=CharField()
        # ),
    )
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = EventosSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))
    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)


def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = EventosCalendar.objects.get(id=id)
        serializer = EventosCalendarSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data, data_user):
    with transaction.atomic():
        usuario = data['usuario']
        data.pop('usuario', None)

        comitentes = data['comitentes']
        data.pop('comitentes', None)

        obj = EventosCalendar(**data)
        obj.autor = data_user
        obj.full_clean()
        obj.save()
        obj.usuario.set(usuario)
        obj.comitentes.set(comitentes)
        
        if(obj.visible==1):
            SendMailCreacionEvento(obj.id)

        return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = EventosCalendar.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        EventosCalendar.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)


def SendMailCreacionEvento(id, mensaje=''):
    objEvento = Get(id)
    fechaInicio = datetime.strptime(objEvento['comienzo'], '%Y-%m-%dT%H:%M:%S')
    objEvento['fechaInicio'] = fechaInicio.strftime("%d/%m/%Y, %H:%M:%S")
    config = ConfiguracionMail.objects.get(id=1)
    # Envia mail a los usuarios
    if((config.casilla!=None) and (config.plantillaCE!=None) and (config.activeCE==True) and (len(objEvento['usuario'])>0)):
        usuarios = User.objects.filter(id__in=objEvento['usuario'])
        for u in usuarios:
            if (u.email != ""):
                casilla = config.casilla
                plantilla = config.plantillaCE
                SendMail([u.email], casilla, plantilla, objEvento, mensaje)
    # Envia mail a los comitentes
    if((config.casilla!=None) and (config.plantillaCE!=None) and (config.activeCE==True) and (len(objEvento['comitentes'])>0)):
        comitentes = Comitentes.objects.filter(id__in=objEvento['comitentes'])
        for c in comitentes:
            if (c.email != ""):
                casilla = config.casilla
                plantilla = config.plantillaCE
                SendMail([c.email], casilla, plantilla, objEvento, mensaje)

def SendMailAvisoEvento():
    config = ConfiguracionMail.objects.get(id=1)
    if((config.casilla!=None) and (config.plantillaAE!=None) and (config.activeAE==True) and (config.diasPreviosAE>0)):
        fechaAviso = (datetime.today() + timedelta(days=config.diasPreviosAE)).strftime("%Y-%m-%d")
        eventos = EventosCalendar.objects.filter(comienzo__date=fechaAviso)
        for evento in eventos:
            serializer = EventosCalendarSerializer(evento, fields=[], depth=None)
            objEvento = serializer.data
            fechaInicio = datetime.strptime(objEvento['comienzo'], '%Y-%m-%dT%H:%M:%S')
            objEvento['fechaInicio'] = fechaInicio.strftime("%d/%m/%Y, %H:%M:%S")
            # Envia mail a los usuarios
            if(len(objEvento['usuario'])>0):
                usuarios = User.objects.filter(id__in=objEvento['usuario'])
                for u in usuarios:
                    if (u.email != ""):
                        casilla = config.casilla
                        plantilla = config.plantillaAE
                        SendMail([u.email], casilla, plantilla, objEvento, '')
            # Envia mail a los comitentes
            if(len(objEvento['comitentes'])>0):
                comitentes = User.objects.filter(id__in=objEvento['comitentes'])
                for c in comitentes:
                    if (c.email != ""):
                        casilla = config.casilla
                        plantilla = config.plantillaAE
                        SendMail([c.email], casilla, plantilla, objEvento, '')