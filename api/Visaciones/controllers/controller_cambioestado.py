
from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_cambioestado import Exists
from ..serializers import VisacionPrecargadaSerializer, VisacionesObservacionesSerializer
from ..models import VisacionPrecargada, VisacionEncomienda, ObservacionVisacion, ControlEstado
from ..services_notificaciones import ServicioNotificaciones

from django.db.models import F, Value
from django.db.models.functions import Concat

from django.db import transaction
from datetime import datetime, timedelta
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
                
                # ✅ CALCULAR FECHAS cuando cambia de "Creado" a "Iniciada"
                _calcular_fechas_visacion(obj)
            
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


def _calcular_fechas_visacion(visacion_obj):
    """
    Calcula fechacaducidad y fechaestimacion cuando una visación cambia de "Creado" a "Iniciada"
    según los días configurados en la plantilla de visación
    """
    try:
        plantilla_visacion = visacion_obj.estadosplantillas
        fecha_hoy = datetime.now().date()
        
        # Calcular fecha de estimación
        if plantilla_visacion.diasestimados:
            visacion_obj.fechaestimacion = fecha_hoy + timedelta(days=plantilla_visacion.diasestimados)
            logger.info(f"Fecha de estimación calculada: {visacion_obj.fechaestimacion} (+{plantilla_visacion.diasestimados} días)")
        else:
            logger.warning(f"Plantilla {plantilla_visacion.id} no tiene días estimados configurados")
        
        # Calcular fecha de caducidad
        if plantilla_visacion.diascaducidad:
            visacion_obj.fechacaducidad = fecha_hoy + timedelta(days=plantilla_visacion.diascaducidad)
            logger.info(f"Fecha de caducidad calculada: {visacion_obj.fechacaducidad} (+{plantilla_visacion.diascaducidad} días)")
        else:
            # Usar valor por defecto de 365 días si no está configurado
            visacion_obj.fechacaducidad = fecha_hoy + timedelta(days=365)
            logger.warning(f"Plantilla {plantilla_visacion.id} no tiene días de caducidad configurados, usando 365 días por defecto")
        
        # Validar que fechacaducidad > fechaestimacion
        if visacion_obj.fechaestimacion and visacion_obj.fechacaducidad:
            if visacion_obj.fechacaducidad <= visacion_obj.fechaestimacion:
                # Ajustar fecha de caducidad para que sea posterior
                visacion_obj.fechacaducidad = visacion_obj.fechaestimacion + timedelta(days=30)
                logger.warning(f"Ajustada fecha de caducidad para que sea posterior a estimación: {visacion_obj.fechacaducidad}")
        
        # Guardar solo los campos de fecha
        visacion_obj.save(update_fields=['fechaestimacion', 'fechacaducidad'])
        
        logger.info(f"Fechas calculadas para visación {visacion_obj.id}: estimación={visacion_obj.fechaestimacion}, caducidad={visacion_obj.fechacaducidad}")
        
    except Exception as e:
        logger.error(f"Error calculando fechas para visación {visacion_obj.id}: {str(e)}")
        # No fallar la transacción principal por este error