from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.contrib.auth.models import User
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso
from django.core.exceptions import PermissionDenied


class SimpleUserSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'email', 'is_active')


class ColaboradoresSelectView(APIView):
    """
    Vista para obtener lista de usuarios que pueden ser asignados como colaboradores
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="visaciones_view"):
                raise PermissionDenied("No tiene permisos para ver colaboradores")
            
            # Obtener usuarios activos
            queryset = User.objects.filter(is_active=True).order_by('username')
            
            # Filtrar por término de búsqueda si se proporciona
            search = request.GET.get('search', '')
            if search:
                queryset = queryset.filter(
                    username__icontains=search
                ) | queryset.filter(
                    first_name__icontains=search
                ) | queryset.filter(
                    last_name__icontains=search
                )
            
            # Limitar resultados
            limit = int(request.GET.get('limit', 50))
            queryset = queryset[:limit]
            
            serializer = SimpleUserSerializer(queryset, many=True)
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


class ColaboradorDetailView(APIView):
    """
    Vista para obtener detalles de un colaborador específico
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, user_id):
        try:
            # Verificar permisos
            if not HasPermiso(request.user.id, permiso_nombre="visaciones_view"):
                raise PermissionDenied("No tiene permisos para ver colaboradores")
            
            user = User.objects.get(id=user_id, is_active=True)
            serializer = SimpleUserSerializer(user)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {"error": "Usuario no encontrado"}, 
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