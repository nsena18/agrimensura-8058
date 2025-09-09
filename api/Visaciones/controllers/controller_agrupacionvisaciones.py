from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist, BadRequest

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_agrupacionvisaciones import Exists
from ..serializers import VisacionEncomiendaSerializer, AgrupacionVisacionesSerializer, AgrupacionDetailSerializer, AgrupacionUpdateSerializer, AgrupacionDeleteSerializer
from ..models import VisacionEncomienda, AgrupacionVisaciones, AgrupacionVisacionesVisacionesEncomiendas, VisacionPrecargada
from Expedientes.models import EncomiendaProfesional
from django.db.models import F, Value
from django.db.models.functions import Concat
from django.db import transaction
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

def List(dto_drml, user=None):
    db_query = AgrupacionVisaciones.objects.all()
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    serialized = AgrupacionVisacionesSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))
    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields=None, depth=None):
    
    if not Exists(id): 
        raise ObjectDoesNotExist(f"No existe AgrupacionVisaciones con ID {id}")
    try:
        agrupacion = get_object_or_404(
            AgrupacionVisaciones.objects.prefetch_related(
                'visaciones_relacionadas__visaciones_encomiendas'
            ),
            pk=id
        )
        serializer = AgrupacionDetailSerializer(
            agrupacion,
            fields=fields if fields else None,
            context={'depth': depth} if depth else {}
        )
        return serializer.data
    except Exception as e:
        print(f"Error al obtener agrupación {id}: {str(e)}")
        return Response(e, status=status.HTTP_400_BAD_REQUEST)

def GetAll(fields=None, depth=None):
    
    try:
        queryset = AgrupacionVisaciones.objects.prefetch_related(
            'visaciones_relacionadas__visaciones_encomiendas'
        ).order_by('id')
        # Serializar los datos
        serializer = AgrupacionDetailSerializer(
            queryset,
            many=True,
            fields=fields,
            context={'depth': depth} if depth else {}
        )
        return serializer.data
        
    except Exception as e:
        BadRequest(e)
        raise
        

def Create(data):
    serializer = AgrupacionVisacionesSerializer(data=data)
    if serializer.is_valid():
        agrupacion = serializer.save()
        return serializer.data
    else:
        print(serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

def Edit(id, data):
    if Exists(id):
        agrupacion = AgrupacionVisaciones.objects.get(pk=1)        
        serializer = AgrupacionUpdateSerializer(
            instance=agrupacion,
            data=data,
            partial=True  # Permite actualización parcial
        )        
        if serializer.is_valid():
            agrupacion_actualizada = serializer.save()
            datos_respuesta = AgrupacionDetailSerializer(
                agrupacion_actualizada
            ).data
            return datos_respuesta
        raise BadRequest(serializer.errors)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        #AgrupacionVisaciones.objects.get(id=id).delete()
        print('dentro eliminar')
        try:
            agrupacion = AgrupacionVisaciones.objects.get(pk=id)    
            serializer = AgrupacionDeleteSerializer(instance=agrupacion)
            success, message = serializer.perform_delete()
            print(success)
            print(message)
            if success:
                return success
            else:
                raise BadRequest({'status': 'error', 'message': message})

        except Exception as e:
            raise BadRequest(e)
    else:
        raise ObjectDoesNotExist(id)
