from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from ..services.services_media import ExistsDocumentosEncomiendas
from ..serializers import DocumentosEncomiendasSerializer
from ..models import DocumentosEncomiendas

from django.db.models import F, Value, Q, Case, When, BooleanField
from django.db.models.functions import Concat

def GetDocumento(id, encomienda_id):
    if ExistsDocumentosEncomiendas(id):
        obj = DocumentosEncomiendas.objects.get(id=id)
        if obj.encomienda_id == int(encomienda_id):
            return obj
        else:
            raise ObjectDoesNotExist(id)
    else:
        raise ObjectDoesNotExist(id)

    serialized = DocumentosEncomiendasSerializer(db_query)

    return serialized.data