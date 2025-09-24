from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_controlestados import Exists
from ..serializers import ControlEstadoSerializer, ControlEstadoLiteSerializer
from ..models import ControlEstado

from django.db.models import F, Value
from django.db.models.functions import Concat

def List(dto_drml, user=None):
    db_query = ControlEstado.objects
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = ControlEstadoSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = ControlEstado.objects.get(id=id)
        serializer = ControlEstadoSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data):
    obj = ControlEstado(**data)
    obj.full_clean()
    obj.save()
    return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = ControlEstado.objects.get(id=id)
        
        # Validar que no se pueda editar el estado "Creado"
        if obj.nombre == 'Creado':
            raise ValueError("El estado 'Creado' no puede ser editado")
        
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()        
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)
def Delete(id):
    if Exists(id):
        obj = ControlEstado.objects.get(id=id)
        
        # Validar que no se pueda eliminar el estado "Creado"
        if obj.nombre == 'Creado':
            raise ValueError("El estado 'Creado' no puede ser eliminado")
        
        obj.delete()
    else:
        raise ObjectDoesNotExist(id)

def Select(dto_drml):
    db_query = ControlEstado.objects.exclude(nombre='Creado')
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    
    serialized = ControlEstadoLiteSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, 1, int_total_rows_filtered)
