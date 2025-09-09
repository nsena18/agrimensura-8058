from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_localidades import Exists
from ..serializers import LocalidadesSerializer
from ..models import Localidades

from django.db.models import F, Value
from django.db.models.functions import Concat

# Listado 
def List(dto_drml):
    db_query = Localidades.objects.filter(debaja=False)
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = LocalidadesSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

# Ver
def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = Localidades.objects.get(id=id)
        serializer = LocalidadesSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
# Agregar
def Create(data):
    obj = Localidades(**data)
    obj.full_clean()
    obj.save()
    return Get(obj.id)

# Editar
def Edit(id, data):
    if Exists(id):
        obj = Localidades.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

# Eliminar
def Delete(id):
    if Exists(id):
        Localidades.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)
