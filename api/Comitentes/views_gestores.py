from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer
from .models import Comitentes
from .serializers import GestoresSerializer, ComitentesSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso
from django.core.exceptions import PermissionDenied


class GestoresListView(APIView):
    """
    Vista para listar y crear Gestores (técnicos)
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_view"):
                raise PermissionDenied("No tiene permisos para ver gestores")
            
            # Obtener solo gestores activos
            queryset = Comitentes.objects.filter(tipo='gestor', debaja=False).order_by('apellido', 'nombre')
            
            # Filtrar por término de búsqueda si se proporciona
            search = request.GET.get('search', '')
            if search:
                queryset = queryset.filter(
                    nombre__icontains=search
                ) | queryset.filter(
                    apellido__icontains=search
                ) | queryset.filter(
                    documento__icontains=search
                )
            
            # Limitar resultados
            limit = int(request.GET.get('limit', 100))
            queryset = queryset[:limit]
            
            serializer = GestoresSerializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except PermissionDenied as ex:
            return Response(
                {"error": "Permisos insuficientes", "detail": str(ex)}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as ex:
            return Response(
                {"error": "Error interno del servidor", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def post(self, request):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_new"):
                raise PermissionDenied("No tiene permisos para crear gestores")
            
            serializer = GestoresSerializer(data=request.data)
            if serializer.is_valid():
                gestor = serializer.save()
                return Response(
                    GestoresSerializer(gestor).data, 
                    status=status.HTTP_201_CREATED
                )
            else:
                return Response(
                    {"error": "Datos inválidos", "detail": serializer.errors}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except PermissionDenied as ex:
            return Response(
                {"error": "Permisos insuficientes", "detail": str(ex)}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as ex:
            return Response(
                {"error": "Error interno del servidor", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GestoresDetailView(APIView):
    """
    Vista para obtener, actualizar y eliminar un Gestor específico
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, gestor_id):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_detail"):
                raise PermissionDenied("No tiene permisos para ver detalles de gestores")
            
            gestor = Comitentes.objects.get(id=gestor_id, tipo='gestor')
            serializer = GestoresSerializer(gestor)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Comitentes.DoesNotExist:
            return Response(
                {"error": "Gestor no encontrado"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as ex:
            return Response(
                {"error": "Permisos insuficientes", "detail": str(ex)}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as ex:
            return Response(
                {"error": "Error interno del servidor", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def put(self, request, gestor_id):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_edit"):
                raise PermissionDenied("No tiene permisos para editar gestores")
            
            gestor = Comitentes.objects.get(id=gestor_id, tipo='gestor')
            serializer = GestoresSerializer(gestor, data=request.data)
            
            if serializer.is_valid():
                gestor_actualizado = serializer.save()
                return Response(
                    GestoresSerializer(gestor_actualizado).data, 
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {"error": "Datos inválidos", "detail": serializer.errors}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Comitentes.DoesNotExist:
            return Response(
                {"error": "Gestor no encontrado"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as ex:
            return Response(
                {"error": "Permisos insuficientes", "detail": str(ex)}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as ex:
            return Response(
                {"error": "Error interno del servidor", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request, gestor_id):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_delete"):
                raise PermissionDenied("No tiene permisos para eliminar gestores")
            
            gestor = Comitentes.objects.get(id=gestor_id, tipo='gestor')
            
            # Marcar como dado de baja en lugar de eliminar físicamente
            gestor.debaja = True
            gestor.save()
            
            return Response(
                {"message": "Gestor dado de baja exitosamente"}, 
                status=status.HTTP_200_OK
            )
                
        except Comitentes.DoesNotExist:
            return Response(
                {"error": "Gestor no encontrado"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as ex:
            return Response(
                {"error": "Permisos insuficientes", "detail": str(ex)}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as ex:
            return Response(
                {"error": "Error interno del servidor", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GestoresSelectView(APIView):
    """
    Vista para obtener lista simplificada de Gestores para selects/dropdowns
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_view"):
                raise PermissionDenied("No tiene permisos para ver gestores")
            
            # Obtener gestores activos
            queryset = Comitentes.objects.filter(
                tipo='gestor', 
                debaja=False
            ).order_by('apellido', 'nombre')
            
            # Filtrar por término de búsqueda si se proporciona
            search = request.GET.get('search', '')
            if search:
                queryset = queryset.filter(
                    nombre__icontains=search
                ) | queryset.filter(
                    apellido__icontains=search
                )
            
            # Limitar resultados
            limit = int(request.GET.get('limit', 50))
            queryset = queryset[:limit]
            
            # Serializer simplificado para selects
            data = []
            for gestor in queryset:
                data.append({
                    'id': gestor.id,
                    'nombre': gestor.nombre,
                    'apellido': gestor.apellido,
                    'apellido_nombre': f"{gestor.apellido}, {gestor.nombre}",
                    'documento': gestor.documento,
                    'telefono': gestor.telefono,
                    'email': gestor.email
                })
            
            return Response(data, status=status.HTTP_200_OK)
            
        except PermissionDenied as ex:
            return Response(
                {"error": "Permisos insuficientes", "detail": str(ex)}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as ex:
            return Response(
                {"error": "Error interno del servidor", "detail": str(ex)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )