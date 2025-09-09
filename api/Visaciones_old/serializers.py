from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer
from .models import VisacionPrecargada, VisacionesEstadosPlantillas, VisacionEncomienda, ObservacionVisacion

from Mails.models import Plantillas
from Mails.serializers import PlantillasSerializer
from Expedientes.serializers import EncomiendaProfesionalSerializer, EncomiendaProfesionalLiteSerializer
from Expedientes.models import EncomiendaProfesional
from Comitentes.serializers import EntidadesSerializer
from Comitentes.models import Entidades
class VisacionPrecargadaSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = VisacionPrecargada
        fields = ('id', 'titulo', 'nombreorganismo', 'correoorganismo1', 'correoorganismo2', 'created_at', 'updated_at')

class VisacionesEstadosPlantillasSerializer(DynamicFieldsModelSerializer):
    # Serializador anidado para la relación ForeignKey
    plantilla = PlantillasSerializer(read_only=True)
    comitentesentidades = EntidadesSerializer(read_only=True)
    # Campo para escritura (solo ID)
    plantilla_id = serializers.PrimaryKeyRelatedField(
        queryset=Plantillas.objects,
        source='plantilla',
        write_only=True,
        required=False,
        allow_null=True
    )

    # Campo para escritura (solo ID)
    comitentesentidades_id = serializers.PrimaryKeyRelatedField(
        queryset=Entidades.objects,
        source='comitentesentidades',
        write_only=True,
        required=False,
        allow_null=True
    )

    class Meta:
        model = VisacionesEstadosPlantillas
        fields = [
            'id',
            'numero',
            'nombre',
            'background',
            'texto',
            'archivoobligatorio',
            'labelarchivo',
            'titulomodal',
            'avanzacliente',
            'activemail',
            'plantilla',        # Para lectura (objeto completo)
            'plantilla_id',    # Para escritura (solo ID)
            'comitentesentidades_id',
            'comitentesentidades',
            'diasestimados',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
        extra_kwargs = {
            'background': {'required': True},
            'texto': {'required': True},
            'labelarchivo': {'required': True},
            'titulomodal': {'required': True}
        }

    def validate_numero(self, value):
        """Validación personalizada para el campo número"""
        if value < 0:
            raise serializers.ValidationError("El número debe ser positivo")
        return value

    def validate(self, data):
        """Validación a nivel de objeto"""
        if data.get('background') == data.get('texto'):
            raise serializers.ValidationError(
                "El color de fondo y el texto no pueden ser iguales"
            )
        return data

class VisacionesEstadosLiteSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = VisacionesEstadosPlantillas
        fields = (
            'id',
            'numero',
            'nombre'
        )
 
class VisacionEncomiendaSerializer(DynamicFieldsModelSerializer):
    # Serializadores anidados para las relaciones
    estadosplantillas = VisacionesEstadosPlantillasSerializer(read_only=True)
    encomiendaprofesional = EncomiendaProfesionalLiteSerializer(read_only=True)

    # Campos para escritura (creación/actualización)
    estadosplantillas_id = serializers.PrimaryKeyRelatedField(
        queryset=VisacionesEstadosPlantillas.objects.all(),
        source='estadosplantillas',
        write_only=True
    )
    encomiendaprofesional_id = serializers.PrimaryKeyRelatedField(
        queryset=EncomiendaProfesional.objects.all(),
        source='encomiendaprofesional',
        write_only=True
    )

    class Meta:
        model = VisacionEncomienda
        fields = (
            'id',
            'estadosplantillas',
            'estadosplantillas_id',
            'encomiendaprofesional',
            'encomiendaprofesional_id',
            'fechacaducidad',
            'fechaestimacion',
            'estado',
            'lista_correlativos',
            'created_at',
            'updated_at'
        )
        read_only_fields = ['created_at', 'updated_at']

    def validate(self, data):
        """
        Validación personalizada para asegurar que fechacaducidad > fechaestimacion
        """
        if 'fechacaducidad' in data and 'fechaestimacion' in data:
            if data['fechacaducidad'] <= data['fechaestimacion']:
                raise serializers.ValidationError(
                    "La fecha de caducidad debe ser posterior a la fecha de estimación"
                )
        return data

class VisacionesObservacionesSerializer(DynamicFieldsModelSerializer):

    archivoAdjunto_url = serializers.SerializerMethodField()

    visacion_encomienda = VisacionEncomiendaSerializer(read_only=True)
    visacionesencomiendas_id = serializers.PrimaryKeyRelatedField(
            queryset=VisacionEncomienda.objects.all(),
            write_only=True, 
            required=False ,
            source='visacion_encomienda_id')

    """ visacionesencomiendas_id = serializers.IntegerField(
        source='visacion_encomienda_id',
        read_only=True
    ) """
    class Meta:
        model = ObservacionVisacion
        fields = ('id', 'visacion_encomienda', 'visacionesencomiendas_id', 'estado', 'fecharegistrada', 'observaciones', 'archivoAdjunto_url', 'archivo')

    def get_archivoAdjunto_url(self, instance):
        if instance.archivo != None and instance.archivo != "":
            return "expedientes/visaciones/cambioestado/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None