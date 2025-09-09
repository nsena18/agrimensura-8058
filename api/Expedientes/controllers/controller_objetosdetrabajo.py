from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_objetosdetrabajo import Exists
from ..serializers import ObjetosDeTrabajoSerializer
from ..models import ObjetosDeTrabajo

from django.db.models import F, Value
from django.db.models.functions import Concat

def List(dto_drml, user=None):
    db_query = ObjetosDeTrabajo.objects
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    serialized = ObjetosDeTrabajoSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = ObjetosDeTrabajo.objects.get(id=id)
        serializer = ObjetosDeTrabajoSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data):
    obj = ObjetosDeTrabajo(**data)
    obj.full_clean()
    obj.save()
    return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = ObjetosDeTrabajo.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        ObjetosDeTrabajo.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)
