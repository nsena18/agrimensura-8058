from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_configuracionmail import Exists
from ..serializers import ConfiguracionMailSerializer
from ..models import ConfiguracionMail

from django.db.models import F, Value
from django.db.models.functions import Concat

from paradigma.utilities import list_reports
import copy

def List(dto_drml):
    db_query = ConfiguracionMail.objects
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = ConfiguracionMailSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = ConfiguracionMail.objects.get(id=id)
        serializer = ConfiguracionMailSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def GetConfig ():
    # si existe la configuracion la captura sino la crea
    if Exists(1):
        obj = ConfiguracionMail.objects.get(id=1)
        serializer = ConfiguracionMailSerializer(obj, fields=([]), depth=(None))
        return serializer.data
    else:
        obj = ConfiguracionMail()
        obj.pk = 1
        obj.save()  
        serializer = ConfiguracionMailSerializer(obj, fields=([]), depth=(None))
        return serializer.data

def Create(data):
    obj = ConfiguracionMail(**data)
    obj.full_clean()
    obj.save()
    return Get(obj.id)

def Edit(id, data, user):
    if Exists(id):
        obj = ConfiguracionMail.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()

        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        ConfiguracionMail.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)


def Export(dto_drml):
    db_query = ConfiguracionMail.objects
    if dto_drml.mode != 3:
        db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    if dto_drml.mode != 3:
        db_query = dto_drml.LimitList(db_query)
    
    fields = [field['id'] for field in dto_drml.fields]

    serialized = ConfiguracionMail(db_query, many=True, fields=(fields), depth=(dto_drml.depth))

    _data = serialized.data

    for _d in _data:
        for key in _d.keys():
            if key == "provincia":
                _d[key] = _d["provincia"]['nombre']

    return list_reports.file_default_export(_data,'ConfiguracionMail',dto_drml)