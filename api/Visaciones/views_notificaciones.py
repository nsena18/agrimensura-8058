from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer
from .models_notificaciones import Notificacion, ConfiguracionNotificacion
from .services_notificaciones import ServicioNotificaciones
from django.contrib.auth.models import User


class NotificacionSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = Notificacion
        fields = [
            'id', 'tipo', 'titulo', 'mensaje', 'estado', 
            'fecha_creacion', 'fecha_envio', 'fecha_lectura',
            'url_accion', 'metadatos'
        ]
        read_only_fields = ['id', 'fecha_creacion', 'fecha_envio', 'fecha_lectura']


class ConfiguracionNotificacionSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = ConfiguracionNotificacion
        fields = [
            'notificar_cambio_estado_visacion',
            'notificar_cambio_etapa_encomienda', 
            'notificar_vencimientos',
            'notificar_caducidades',
            'notificar_por_email',
            'notificar_en_sistema'
        ]


class NotificacionesListView(APIView):
    """
    Vista para obtener las notificaciones del usuario actual
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Parámetros de consulta
            solo_no_leidas = request.GET.get('solo_no_leidas', 'false').lower() == 'true'
            limite = int(request.GET.get('limite', 50))
            
            # Obtener notificaciones
            notificaciones = ServicioNotificaciones.obtener_notificaciones_usuario(
                usuario=request.user,
                solo_no_leidas=solo_no_leidas,
                limite=limite
            )
            
            serializer = NotificacionSerializer(notificaciones, many=True)
            
            # Información adicional
            total_no_leidas = ServicioNotificaciones.contar_no_leidas(request.user)
            
            return Response({
                'notificaciones': serializer.data,
                'total_no_leidas': total_no_leidas,
                'total_mostradas': len(serializer.data)
            }, status=status.HTTP_200_OK)
            
        except Exception as ex:
            return Response(
                {"error": "Error obteniendo notificaciones", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class NotificacionDetailView(APIView):
    """
    Vista para manejar una notificación específica
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, notificacion_id):
        try:
            notificacion = Notificacion.objects.get(
                id=notificacion_id,
                usuario_destinatario=request.user
            )
            
            serializer = NotificacionSerializer(notificacion)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Notificacion.DoesNotExist:
            return Response(
                {"error": "Notificación no encontrada"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as ex:
            return Response(
                {"error": "Error obteniendo notificación", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def patch(self, request, notificacion_id):
        """
        Marcar notificación como leída
        """
        try:
            success = ServicioNotificaciones.marcar_como_leida(
                notificacion_id=notificacion_id,
                usuario=request.user
            )
            
            if success:
                return Response(
                    {"message": "Notificación marcada como leída"}, 
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {"error": "Notificación no encontrada"}, 
                    status=status.HTTP_404_NOT_FOUND
                )
                
        except Exception as ex:
            return Response(
                {"error": "Error actualizando notificación", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class NotificacionesAccionesView(APIView):
    """
    Vista para acciones masivas sobre notificaciones
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            accion = request.data.get('accion')
            
            if accion == 'marcar_todas_leidas':
                cantidad = ServicioNotificaciones.marcar_todas_como_leidas(request.user)
                return Response({
                    "message": f"{cantidad} notificaciones marcadas como leídas"
                }, status=status.HTTP_200_OK)
            
            else:
                return Response(
                    {"error": "Acción no válida"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Exception as ex:
            return Response(
                {"error": "Error ejecutando acción", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ConfiguracionNotificacionesView(APIView):
    """
    Vista para manejar la configuración de notificaciones del usuario
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            config = ServicioNotificaciones._obtener_configuracion_usuario(request.user)
            serializer = ConfiguracionNotificacionSerializer(config)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Exception as ex:
            return Response(
                {"error": "Error obteniendo configuración", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def put(self, request):
        try:
            config = ServicioNotificaciones._obtener_configuracion_usuario(request.user)
            serializer = ConfiguracionNotificacionSerializer(config, data=request.data)
            
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            else:
                return Response(
                    {"error": "Datos inválidos", "detail": serializer.errors}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Exception as ex:
            return Response(
                {"error": "Error actualizando configuración", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class EstadisticasNotificacionesView(APIView):
    """
    Vista para obtener estadísticas de notificaciones
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            usuario = request.user
            
            # Contar notificaciones por estado
            from django.db.models import Count
            from .models_notificaciones import EstadoNotificacion
            
            estadisticas = Notificacion.objects.filter(
                usuario_destinatario=usuario
            ).values('estado').annotate(
                cantidad=Count('id')
            )
            
            # Contar por tipo
            por_tipo = Notificacion.objects.filter(
                usuario_destinatario=usuario
            ).values('tipo').annotate(
                cantidad=Count('id')
            )
            
            # Total no leídas
            total_no_leidas = ServicioNotificaciones.contar_no_leidas(usuario)
            
            return Response({
                'por_estado': list(estadisticas),
                'por_tipo': list(por_tipo),
                'total_no_leidas': total_no_leidas
            }, status=status.HTTP_200_OK)
            
        except Exception as ex:
            return Response(
                {"error": "Error obteniendo estadísticas", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )