from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_plantillas import Exists
from ..serializers import PlantillasSerializer
from ..models import Plantillas

from django.db.models import F, Value
from django.db.models.functions import Concat

import os
import uuid
from django.core.files.storage import default_storage
from django.conf import settings

def List(dto_drml):
    db_query = Plantillas.objects.filter(debaja=False)
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = PlantillasSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = Plantillas.objects.get(id=id)
        serializer = PlantillasSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data):
    obj = Plantillas(**data)
    obj.full_clean()
    obj.save()
    return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = Plantillas.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        Plantillas.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)


def PostImage(data):
    if 'image' not in data:
        return FieldDoesNotExist()
    
    image = data.get('image')
    
    subfolder = 'images_email'
    file_name = f"{uuid.uuid4().hex}_{image.name}"
    file_path = os.path.join(subfolder, file_name)

    file_name = default_storage.save(file_path, image)

    file_url = os.path.join(settings.MEDIA_URL, file_name)
    full_url = f"{settings.SITE_URL}{file_url}"

    return full_url
