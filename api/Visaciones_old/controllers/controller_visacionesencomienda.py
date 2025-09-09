from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_visacionesencomiendas import Exists
from ..serializers import VisacionEncomiendaSerializer
from ..models import VisacionEncomienda
from Expedientes.models import EncomiendaProfesional
from django.db.models import F, Value
from django.db.models.functions import Concat
from django.db import transaction

def List(dto_drml, user=None):
    db_query = VisacionEncomienda.objects
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = VisacionEncomiendaSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = VisacionEncomienda.objects.get(id=id)
        serializer = VisacionEncomiendaSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)

def Create(data):
    obj = VisacionEncomienda(**data)
    obj.full_clean()
    obj.save()

    #obj.proximosEstado = proximosEstado
    #obj.save()

    return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = VisacionEncomienda.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        #obj.proximosEstado.set(proximosEstado)
        #obj.save()
        
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        VisacionEncomienda.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)

def GetVisacionesEncomiendas(idEncomienda, fields = None, depth = None):
    if EncomiendaProfesional.objects.filter(id=idEncomienda).exists():
        observaciones = VisacionEncomienda.objects.filter(encomiendaprofesional_id=idEncomienda)
        serializer = VisacionEncomiendaSerializer(
            observaciones,
            many=True, 
            fields=fields or None,
            depth=depth or None
        )
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)