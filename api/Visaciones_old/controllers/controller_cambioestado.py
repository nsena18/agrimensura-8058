
from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_cambioestado import Exists
from ..serializers import VisacionPrecargadaSerializer, VisacionesObservacionesSerializer
from ..models import VisacionPrecargada, VisacionEncomienda, ObservacionVisacion

from django.db.models import F, Value
from django.db.models.functions import Concat

from django.db import transaction

def CambioEstado(id, data, archivoAdjunto):
    if Exists(id):
        with transaction.atomic():
            obj = VisacionEncomienda.objects.get(id=id)
            obj.estado = data['estado']
            obj.save()

            objCambioEstado = ObservacionVisacion(**data)
            objCambioEstado.visacion_encomienda = obj
            objCambioEstado.save()

            if (archivoAdjunto!=None):
                objCambioEstado.archivo = archivoAdjunto
                objCambioEstado.save()        
    else:
        raise ObjectDoesNotExist(id)
    
def Get(id_visacion, fields = None, depth = None):
    if Exists(id_visacion):
        observaciones = ObservacionVisacion.objects.filter(visacion_encomienda_id=id_visacion)
        serializer = VisacionesObservacionesSerializer(
            observaciones,
            many=True, 
            fields=fields or None,
            depth=depth or None
        )
        return serializer.data
    else:
        raise ObjectDoesNotExist(id_visacion)
    
def RestrocederEstado(id):
    if ((Exists(id))):
        with transaction.atomic():
            obj = VisacionEncomienda.objects.get(id=id)
            if obj.estado == 'Definitiva':
                obj.estado = 'Observada'
            elif obj.estado == 'Observada':
                obj.estado = 'Previa'
            obj.save()

    else:
        raise ObjectDoesNotExist(id)


def getArchivoAdjuntoCE(id):
    if ObservacionVisacion.objects.filter(id=id).exists():
        return ObservacionVisacion.objects.get(id=id).archivo
    else:
        raise ObjectDoesNotExist(id)