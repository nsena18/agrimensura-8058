from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_mediosdepago import Exists
from ..serializers import MediosDePagoSerializer
from ..models import MediosDePago

from django.db.models import F, Value
from django.db.models.functions import Concat
from datetime import datetime, timedelta

from Mails.models import Casillas, Plantillas, ConfiguracionMail
from Mails.send import SendMail

from Comitentes.models import Comitentes
from django.db import transaction

def List(dto_drml, user):
    db_query = MediosDePago.objects
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = MediosDePagoSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = MediosDePago.objects.get(id=id)
        serializer = MediosDePagoSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data):
    with transaction.atomic():
        obj = MediosDePago(**data)
        obj.full_clean()
        obj.save()

        return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = MediosDePago.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        MediosDePago.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)