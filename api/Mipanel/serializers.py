from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import Notas, TipoEventos, EventosCalendar
from users.serializers import UserSerializer, UserLiteSerializer
from users.models import User

from Comitentes.models import Comitentes
from Comitentes.serializers import ComitentesSerializer

from Expedientes.models import EncomiendaProfesional
from Expedientes.serializers import EncomiendaProfesionalSerializer, EncomiendaProfesionalLiteSerializer

class NotasSerializer(DynamicFieldsModelSerializer):
    autor = UserLiteSerializer(read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='autor', allow_null=True, required=False)

    destinatario = UserLiteSerializer(read_only=True)
    destinatario_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='destinatario', allow_null=True, required=False)
    
    encomiendaProfesional = EncomiendaProfesionalLiteSerializer(read_only=True)
    encomiendaProfesional_id = serializers.PrimaryKeyRelatedField(queryset=EncomiendaProfesional.objects, write_only=True, source='encomiendaProfesional', allow_null=True, required=False)

    class Meta:
        model = Notas
        fields = ('id', 'descripcion', 'fecha', 'autor', 'autor_id', 'destinatario', 'destinatario_id', 'encomiendaProfesional', 'encomiendaProfesional_id')

class TipoEventosSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = TipoEventos
        fields = ('id', 'nombre', 'backgroundColor', 'color', 'debaja')        


class EventosCalendarSerializer(DynamicFieldsModelSerializer):
    autor = UserLiteSerializer(read_only=True)

    tipoEvento = TipoEventosSerializer(read_only=True)
    tipoEvento_id = serializers.PrimaryKeyRelatedField(queryset=TipoEventos.objects, write_only=True, source='tipoEvento')

    # usuario = UserSerializer(read_only=True)
    # usuario_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='usuario', allow_null=True, required=False)

    encomiendaProfesional = EncomiendaProfesionalSerializer(read_only=True)
    encomiendaProfesional_id = serializers.PrimaryKeyRelatedField(queryset=EncomiendaProfesional.objects, write_only=True, source='encomiendaProfesional', allow_null=True, required=False)

    class Meta:
        model = EventosCalendar
        fields = ('id', 'nombre', 'tipoEvento', 'tipoEvento_id', 'comienzo', 'fin', 'descripcion', 'visible', 'usuario', 
                    'autor', 'debaja', 'encomiendaProfesional', 'encomiendaProfesional_id', 'comitentes')  


class EventosCalendarSerializerLight(DynamicFieldsModelSerializer):
    autor = UserLiteSerializer(read_only=True)

    tipoEvento = TipoEventosSerializer(read_only=True)
    tipoEvento_id = serializers.PrimaryKeyRelatedField(queryset=TipoEventos.objects, write_only=True, source='tipoEvento')

    usuario = UserLiteSerializer(read_only=True)
    usuario_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='usuario', allow_null=True, required=False)

    class Meta:
        model = EventosCalendar
        fields = ('id', 'nombre', 'tipoEvento', 'tipoEvento_id', 'comienzo', 'fin', 'descripcion', 'visible', 'usuario', 'usuario_id', 
                    'autor', 'debaja')

class EventosSerializer(DynamicFieldsModelSerializer):

    titulo = serializers.CharField(read_only=True)
    backgroundColor = serializers.CharField(read_only=True)
    color = serializers.CharField(read_only=True)
    tipoEventoNombre = serializers.CharField(read_only=True)
    
    usuario = UserLiteSerializer(read_only=True, many=True)
    comitentes = ComitentesSerializer(read_only=True, many=True)

    class Meta:
        model = EventosCalendar
        fields = ('id', 'titulo', 'comienzo', 'fin', 'backgroundColor', 'color', 'descripcion', 'tipoEventoNombre', 'visible', 'usuario', 'comitentes')