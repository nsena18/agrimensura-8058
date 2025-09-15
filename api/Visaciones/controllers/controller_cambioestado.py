
from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_cambioestado import Exists
from ..serializers import VisacionPrecargadaSerializer, VisacionesObservacionesSerializer
from ..models import VisacionPrecargada, VisacionEncomienda, ObservacionVisacion, ControlEstado
from ..services_notificaciones import ServicioNotificaciones

from django.db.models import F, Value
from django.db.models.functions import Concat

from django.db import transaction
import logging

logger = logging.getLogger(__name__)

def CambioEstado(id, data, archivoAdjunto, estado_id):
    if Exists(id):
        with transaction.atomic():
            obj = VisacionEncomienda.objects.get(id=id)
            
            # Guardar estado anterior para notificaciones
            estado_anterior = obj.controlestados
            
            # Cambiar al nuevo estado
            nuevo_estado = ControlEstado.objects.get(id=estado_id)
            
            # Validar transición desde "Creado" solo a "inicio"
            if estado_anterior.nombre == 'Creado':
                if nuevo_estado.nombre.lower() != 'inicio':
                    raise ValueError("Desde el estado 'Creado' solo se puede cambiar al estado 'inicio'")
            
            obj.controlestados = nuevo_estado
            obj.save()

            # Crear observación del cambio
            objCambioEstado = ObservacionVisacion(**data)
            objCambioEstado.visacion_encomienda = obj
            objCambioEstado.save()

            if (archivoAdjunto!=None):
                objCambioEstado.archivo = archivoAdjunto
                objCambioEstado.save()
            
            # Enviar notificación al colaborador del nuevo estado
            try:
                ServicioNotificaciones.notificar_cambio_estado_visacion(
                    visacion_encomienda=obj,
                    estado_anterior=estado_anterior,
                    estado_nuevo=nuevo_estado
                )
                logger.info(f"Notificación enviada para cambio de estado de visación {id}")
            except Exception as e:
                logger.error(f"Error enviando notificación para visación {id}: {str(e)}")
                # No fallar la transacción por error de notificación
                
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