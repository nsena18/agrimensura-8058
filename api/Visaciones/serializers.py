from Comitentes.models import Entidades
from Comitentes.serializers import EntidadesSerializer
from django.db import transaction
from django.contrib.auth.models import User
from Expedientes.models import EncomiendaProfesional
from Expedientes.serializers import (EncomiendaProfesionalLiteSerializer,
                                     EncomiendaProfesionalSerializer)
from Mails.models import Plantillas
from Mails.serializers import PlantillasSerializer
from paradigma.serializers.model_serializers import \
    DynamicFieldsModelSerializer
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import (AgrupacionVisaciones,
                     AgrupacionVisacionesVisacionesEncomiendas, ControlEstado,
                     ObservacionVisacion, VisacionEncomienda,
                     VisacionesEstadosPlantillas, VisacionPrecargada)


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
    vencimiento_notificacion_entidad_active = serializers.BooleanField(
        default=False,
        required=False,
        allow_null=True
    )
    vencimiento_plantilla_id = serializers.PrimaryKeyRelatedField(
        queryset=Plantillas.objects,
        required=False,
        allow_null=True
    )

    caducidad_notificacion_interno_active = serializers.BooleanField(
        default=False,
        required=False,
        allow_null=True
    )
    caducidad_plantilla_id = serializers.PrimaryKeyRelatedField(
        queryset=Plantillas.objects,
        required=False,
        allow_null=True
    )
    caducidad_dias_previos = serializers.IntegerField(
        default=0,
        required=False,
        allow_null=True
    )
    
    colaborador_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='colaborador',
        write_only=True,
        required=False,
        allow_null=True,
        help_text='ID del usuario colaborador responsable de este estado'
    )
    
    colaborador_nombre = serializers.CharField(
        source='colaborador.username',
        read_only=True,
        help_text='Nombre del colaborador responsable'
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
            'plantilla',
            'plantilla_id',
            'comitentesentidades_id',
            'comitentesentidades',
            'diasestimados',
            'diascaducidad',
            'created_at',
            'updated_at',
            'listaestadosid',
            'vencimiento_notificacion_entidad_active',
            'vencimiento_plantilla_id',
            'caducidad_notificacion_interno_active',
            'caducidad_plantilla_id',
            'caducidad_dias_previos',
            'colaborador_id',
            'colaborador_nombre'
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
            'nombre',
            'diasestimados',
            'diascaducidad',
        )

class ControlEstadoLiteSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = ControlEstado
        fields = (
            'id',
            'numero',
            'nombre',
            'color_fondo'
        )

class VisacionEncomiendaSerializer(DynamicFieldsModelSerializer):
    # Serializadores anidados para las relaciones
    idGrupoVisacion = serializers.CharField(
        required=False,
        allow_null=True,
        write_only=True  # Solo para escritura, no aparece en la lectura
    )
    controlestados = ControlEstadoLiteSerializer(read_only=True)
    estadosplantillas = VisacionesEstadosPlantillasSerializer(read_only=True)
    encomiendaprofesional = EncomiendaProfesionalLiteSerializer(read_only=True)

    encomiendaprofesional_comitente_nombre = serializers.CharField(read_only=True)
    estadosplantillas_nombre = serializers.CharField(read_only=True)
    encomiendaprofesional_nroOrden = serializers.CharField(read_only=True)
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
    estado_id = serializers.IntegerField(
        source='controlestados.id',
        read_only=True
    )
    # Campo para escritura
    estado_id_write = serializers.PrimaryKeyRelatedField(
        queryset=ControlEstado.objects.all(),
        source='controlestados',
        write_only=True,
        required=False
    )
    nro_expediente = serializers.CharField(
        required=False,
        allow_null=True,
        allow_blank=True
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
            'controlestados',
            'estado_id',
            'estado_id_write',
            'idGrupoVisacion',
            'lista_correlativos',
            'created_at',
            'encomiendaprofesional_comitente_nombre',
            'estadosplantillas_nombre',
            'encomiendaprofesional_nroOrden',
            'nro_expediente',
            'updated_at',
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
            required=False,
            source='visacion_encomienda_id')

    class Meta:
        model = ObservacionVisacion
        fields = ('id', 'visacion_encomienda', 'visacionesencomiendas_id', 'estado', 'fecharegistrada', 'observaciones', 'archivoAdjunto_url', 'archivo')
        extra_kwargs = {
            'archivo': {'required': False, 'allow_null': True}
        }

    def get_archivoAdjunto_url(self, instance):
        if instance.archivo != None and instance.archivo != "":
            return "expedientes/visaciones/cambioestado/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None


class AgrupacionVisacionesSerializer(DynamicFieldsModelSerializer):
    #visaciones = serializers.SerializerMethodField()
    visaciones_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="Lista de IDs de visaciones a relacionar"
    )
    visaciones = serializers.SerializerMethodField()

    class Meta:
        model = AgrupacionVisaciones
        fields = (
            'id',
            'nombre_grupo',
            'created_at',
            'updated_at',
            'visaciones_ids',
            'visaciones'
        )
        read_only_fields = ('created_at', 'updated_at')

    def __init__(self, *args, **kwargs):
        # Obtener campos dinámicos si existen
        fields = kwargs.pop('fields', None)
        super().__init__(*args, **kwargs)

        # Configuración de campos dinámicos
        if fields is not None:
            allowed = set(fields)
            existing = set(self.fields)
            for field_name in existing - allowed:
                self.fields.pop(field_name)

    def validate_visaciones_ids(self, value):
        from .models import VisacionesEstadosPlantillas

        if not isinstance(value, list):
            raise ValidationError("Debe ser una lista de IDs")

        if value:
            existentes = VisacionesEstadosPlantillas.objects.filter(id__in=value).values_list('id', flat=True)
            no_existentes = set(value) - set(existentes)
            if no_existentes:
                raise ValidationError(f"Las siguientes visaciones no existen: {no_existentes}")

        return value

    def create(self, validated_data):
        visaciones_ids = validated_data.pop('visaciones_ids', [])

        with transaction.atomic():
            agrupacion = super().create(validated_data)

            if visaciones_ids:
                self._create_relations(agrupacion, visaciones_ids)

            return agrupacion

    def update(self, instance, validated_data):
        visaciones_ids = validated_data.pop('visaciones_ids', None)

        with transaction.atomic():
            agrupacion = super().update(instance, validated_data)

            if visaciones_ids is not None:
                self._sync_relations(agrupacion, visaciones_ids)

            return agrupacion

    def _create_relations(self, agrupacion, visaciones_ids):
        from .models import AgrupacionVisacionesVisacionesEncomiendas

        relaciones = [
            AgrupacionVisacionesVisacionesEncomiendas(
                agrupacion_visaciones=agrupacion,
                visaciones_encomiendas_id=visacion_id
            )
            for visacion_id in visaciones_ids
        ]
        AgrupacionVisacionesVisacionesEncomiendas.objects.bulk_create(relaciones)

    def _sync_relations(self, agrupacion, visaciones_ids):
        current_relations = agrupacion.agrupacionvisacionesvisacionesencomiendas_set.all()
        current_ids = set(rel.visaciones_encomiendas_id for rel in current_relations)
        new_ids = set(visaciones_ids)

        # Eliminar relaciones que ya no existen
        ids_to_remove = current_ids - new_ids
        if ids_to_remove:
            agrupacion.agrupacionvisacionesvisacionesencomiendas_set.filter(
                visaciones_encomiendas_id__in=ids_to_remove
            ).delete()

        # Añadir nuevas relaciones
        ids_to_add = new_ids - current_ids
        if ids_to_add:
            self._create_relations(agrupacion, ids_to_add)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        if self.context.get('show_visaciones', False):
            visaciones = instance.visaciones_relacionadas.all()
            representation['visaciones'] = VisacionesEstadosPlantillasSerializer(
                visaciones, many=True
            ).data
        return representation
    def get_visaciones(self, obj):
        """Usa el related_name correcto aquí"""
        relaciones = obj.visaciones_relacionadas.all().select_related('visaciones_encomiendas')
        visaciones = [rel.visaciones_encomiendas for rel in relaciones]

        return VisacionesEstadosPlantillasSerializer(
            visaciones,
            many=True,
            context=self.context
        ).data


class AgrupacionDetailSerializer(DynamicFieldsModelSerializer):
    visaciones = serializers.SerializerMethodField()

    class Meta:
        model = AgrupacionVisaciones
        fields = '__all__'

    def get_visaciones(self, obj):
        # Obtener todas las visaciones relacionadas a través de la tabla intermedia
        relaciones = obj.visaciones_relacionadas.all().select_related('visaciones_encomiendas')
        visaciones = [rel.visaciones_encomiendas for rel in relaciones]
        return VisacionesEstadosLiteSerializer(
            visaciones,
            many=True,
            context=self.context
        ).data

class AgrupacionUpdateSerializer(DynamicFieldsModelSerializer):
    visaciones_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="Lista de IDs de visaciones para actualizar relaciones"
    )

    class Meta:
        model = AgrupacionVisaciones
        fields = ['id', 'nombre_grupo', 'visaciones_ids', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at']

    def update(self, instance, validated_data):
        visaciones_ids = validated_data.pop('visaciones_ids', None)

        with transaction.atomic():
            # Actualizar campos básicos
            instance = super().update(instance, validated_data)

            # Actualizar relaciones si se proporcionan IDs
            if visaciones_ids is not None:
                self._sincronizar_relaciones(instance, visaciones_ids)

            return instance

    def _sincronizar_relaciones(self, agrupacion, nuevos_ids):
        from .models import AgrupacionVisacionesVisacionesEncomiendas

        # Convertir a conjuntos para operaciones eficientes
        actuales_ids = set(agrupacion.visaciones_relacionadas.values_list('visaciones_encomiendas_id', flat=True))
        nuevos_ids = set(nuevos_ids)

        # IDs para eliminar
        ids_a_eliminar = actuales_ids - nuevos_ids
        if ids_a_eliminar:
            agrupacion.visaciones_relacionadas.filter(visaciones_encomiendas_id__in=ids_a_eliminar).delete()

        # IDs para agregar
        ids_a_agregar = nuevos_ids - actuales_ids
        if ids_a_agregar:
            relaciones = [
                AgrupacionVisacionesVisacionesEncomiendas(
                    agrupacion_visaciones=agrupacion,
                    visaciones_encomiendas_id=visacion_id
                )
                for visacion_id in ids_a_agregar
            ]
            AgrupacionVisacionesVisacionesEncomiendas.objects.bulk_create(relaciones)

class AgrupacionDeleteSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = AgrupacionVisaciones
        fields = ['id']

    def perform_delete(self):
        try:
            with transaction.atomic():
                # 1. Eliminar todas las relaciones en la tabla intermedia
                self.instance.visaciones_relacionadas.all().delete()

                # 2. Eliminar el registro padre
                self.instance.delete()

                return True, "Eliminación completada exitosamente"

        except Exception as e:
            return False, f"Error durante la eliminación: {str(e)}"
class AgrupacionVisacionVisacionEncomiendaSerializer(DynamicFieldsModelSerializer):
    agrupacion_visaciones_nombre = serializers.CharField(
        source='agrupacion_visaciones.nombre_grupo',
        read_only=True
    )
    visaciones_encomiendas_info = serializers.SerializerMethodField()

    class Meta:
        model = AgrupacionVisacionesVisacionesEncomiendas
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def get_visaciones_encomiendas_info(self, obj):
        return {
            'id': obj.visaciones_encomiendas.id,
            'fechacaducidad': obj.visaciones_encomiendas.fechacaducidad,
            'estado': obj.visaciones_encomiendas.estado
        }

class VisacionesEncomiendasConAgrupacionesSerializer(DynamicFieldsModelSerializer):
    agrupaciones = serializers.SerializerMethodField()

    class Meta:
        model = VisacionEncomienda
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def get_agrupaciones(self, obj):
        agrupaciones = obj.agrupacionvisacionesvisacionesencomiendas_set.all()
        return AgrupacionVisacionesSerializer(
            [av.agrupacion_visaciones for av in agrupaciones],
            many=True
        ).data

class AgrupacionVisacionesConVisacionesSerializer(DynamicFieldsModelSerializer):
    visaciones = serializers.SerializerMethodField()
    class Meta:
        model = AgrupacionVisaciones
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def get_visaciones(self, obj):
        visaciones = obj.agrupacionvisacionesvisacionesencomiendas_set.all()
        return VisacionEncomiendaSerializer(
            [av.visaciones_encomiendas for av in visaciones],
            many=True
        ).data

class ControlEstadoSerializer(DynamicFieldsModelSerializer):
    colaborador_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='colaborador',
        write_only=True,
        required=False,
        allow_null=True,
        help_text='ID del usuario colaborador responsable de este estado'
    )
    
    colaborador_nombre = serializers.CharField(
        source='colaborador.username',
        read_only=True,
        help_text='Nombre del colaborador responsable'
    )
    
    class Meta:
        model = ControlEstado
        fields = '__all__'
        read_only_fields = ('id',)

    def validate_numero(self, value):
        if value < 0:
            raise serializers.ValidationError("El número debe ser 0 o positivo")
        return value

    def validate(self, data):
        # Puedes agregar validaciones que involucren múltiples campos aquí
        return data

