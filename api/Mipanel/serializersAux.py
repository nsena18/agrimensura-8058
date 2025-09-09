from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import Notas, TipoEventos, EventosCalendar
from users.serializers import UserSerializer
from users.models import User

class TipoEventosSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = TipoEventos
        fields = ('id', 'nombre', 'backgroundColor', 'color', 'debaja')        

        
class EventosSerializer(DynamicFieldsModelSerializer):

    tipoEvento = TipoEventosSerializer(read_only=True)

    titulo = serializers.CharField(read_only=True)
    backgroundColor = serializers.CharField(read_only=True)
    color = serializers.CharField(read_only=True)
    tipoEventoNombre = serializers.CharField(read_only=True)
    visibleNombre = serializers.CharField(read_only=True)
    class Meta:
        model = EventosCalendar
        fields = ('id', 'titulo', 'nombre', 'comienzo', 'fin', 'backgroundColor', 'color', 'descripcion', 'tipoEventoNombre', 'visibleNombre', 'tipoEvento')

class NotasSerializer(DynamicFieldsModelSerializer):
    autor = UserSerializer(read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='autor', allow_null=True, required=False)

    destinatario = UserSerializer(read_only=True)
    destinatario_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='destinatario', allow_null=True, required=False)

    class Meta:
        model = Notas
        fields = ('id', 'descripcion', 'fecha', 'autor', 'autor_id', 'destinatario', 'destinatario_id')