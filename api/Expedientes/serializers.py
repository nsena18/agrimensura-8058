from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import ObjetosDeTrabajo, TiposDeEncomienda, EstadoLotes, SituacionLotes, EncomiendaProfesional, CambioEstadoEncomiendaProfesional, DocumentosEncomiendas, EstadosEncomienda, DiasEstimadosEncomienda
from Comitentes.serializers import Comitentes, ComitentesSerializer
from CuentasCorrientes.serializersAux import AplicacionesEncomiendaSerializer, CuentasCorrientesSerializer
from django.contrib.auth.models import User

from Mails.models import Plantillas
from Mails.serializers import PlantillasSerializer

from Mipanel.serializersAux import EventosSerializer, NotasSerializer

from Geograficas.models import Provincias, Localidades
from Geograficas.serializers import ProvinciasSerializer, LocalidadesSerializer

from .services.services_media import hash_key
import os

class TiposDeEncomiendaSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = TiposDeEncomienda
        fields = ('id', 'nombre', 'abreviatura')

class ObjetosDeTrabajoSerializer(DynamicFieldsModelSerializer):

    tipoEncomienda = TiposDeEncomiendaSerializer(read_only=True)
    tipoEncomienda_id = serializers.PrimaryKeyRelatedField(queryset=TiposDeEncomienda.objects, write_only=True, allow_null=True, source='tipoEncomienda')

    class Meta:
        model = ObjetosDeTrabajo
        fields = ('id', 'nombre', 'abreviatura', 'tipoEncomienda', 'tipoEncomienda_id')

class EstadosEncomiendaAuxSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = EstadosEncomienda
        fields = ('id', 'numero', 'nombre', 'iconoEstado')

class EstadosEncomiendaSerializer(DynamicFieldsModelSerializer):

    proximosEstado = EstadosEncomiendaAuxSerializer(read_only=True, many=True)

    plantilla = PlantillasSerializer(read_only=True)
    plantilla_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, write_only=True, allow_null=True, source='plantilla')
    
    colaborador_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='colaborador',
        write_only=True,
        required=False,
        allow_null=True,
        help_text='ID del usuario colaborador responsable de esta etapa'
    )
    
    colaborador_nombre = serializers.CharField(
        source='colaborador.username',
        read_only=True,
        help_text='Nombre del colaborador responsable'
    )

    class Meta:
        model = EstadosEncomienda
        fields = ('id', 'numero', 'nombre', 'background', 'texto', 'ordenamiento', 'diasEstimados',
                'permisosNivel1', 'permisosNivel2', 'archivoObligatorio', 'labelArchivo', 'dobleArchivo', 'archivoObligatorio2', 
                'labelArchivo2', 'proximosEstado', 'sePuedeAvanzar', 'mensajeError', 'tituloModal', 'primerEstado', 'editarEncomienda',
                'anvazaCliente', 'iconoEstado', 'plantilla', 'plantilla_id', 'activeMail', 'mostrarImporte', 'colaborador_id', 'colaborador_nombre')


class EstadoLotesSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = EstadoLotes
        fields = ('id', 'nombre', 'descripcion')


class SituacionLotesSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = SituacionLotes
        fields = ('id', 'nombre', 'descripcion')


class CambioEstadoEncomiendaProfesional2Serializer(DynamicFieldsModelSerializer):

    archivoAdjunto_url = serializers.SerializerMethodField()
    archivoAdjunto2_url = serializers.SerializerMethodField()

    class Meta:
        model = CambioEstadoEncomiendaProfesional
        fields = ('id', 'estadoAnterior', 'estado', 'fecha', 'observaciones', 'archivoAdjunto_url', 'archivoAdjunto',
                    'archivoAdjunto2', 'archivoAdjunto2_url')

    def get_archivoAdjunto_url(self, instance):
        if instance.archivoAdjunto != None and instance.archivoAdjunto != "":
            return "expedientes/encomiendaprofesional/cambioestado/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None

    def get_archivoAdjunto2_url(self, instance):
        if instance.archivoAdjunto2 != None and instance.archivoAdjunto2 != "":
            return "expedientes/encomiendaprofesional/cambioestado/archivoadjunto2/" + str(instance.id) + "/"
        else:
            return None


class DocumentosEncomiendasSerializer(DynamicFieldsModelSerializer):
    id = serializers.IntegerField(allow_null=True, required=False)
    archivo = serializers.FileField(allow_null=True, required=False, write_only=True)
    nombre = serializers.SerializerMethodField()
    hash = serializers.SerializerMethodField()

    class Meta:
        model = DocumentosEncomiendas
        fields = ('id','archivo', 'nombre', 'hash')

    def get_nombre(self, obj):
        return os.path.basename(obj.archivo.path)

    def get_hash(self, obj):
        return hash_key(str(obj.key))

class DiasEstimadosEncomiendaSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = DiasEstimadosEncomienda
        fields = ('id', 'estado', 'diasEstimados', 'habilitado')

class EncomiendaProfesionalSerializer(DynamicFieldsModelSerializer):

    archivoAdjunto_url = serializers.SerializerMethodField()

    comitente = ComitentesSerializer(read_only=True)
    comitente_id = serializers.PrimaryKeyRelatedField(queryset=Comitentes.objects, write_only=True, source='comitente')
    
    # Gestor (técnico responsable)
    gestor = ComitentesSerializer(read_only=True)
    gestor_id = serializers.PrimaryKeyRelatedField(
        queryset=Comitentes.objects.filter(tipo='gestor'),
        write_only=True,
        source='gestor',
        required=False,
        allow_null=True,
        help_text='Gestor técnico responsable de la encomienda'
    )

    tipoEncomienda = TiposDeEncomiendaSerializer(read_only=True)
    tipoEncomienda_id = serializers.PrimaryKeyRelatedField(queryset=TiposDeEncomienda.objects, write_only=True, allow_null=True, source='tipoEncomienda')

    objeto = ObjetosDeTrabajoSerializer(read_only=True)
    objeto_id = serializers.PrimaryKeyRelatedField(queryset=ObjetosDeTrabajo.objects, write_only=True, source='objeto')

    estadoLote = EstadoLotesSerializer(read_only=True)
    estadoLote_id = serializers.PrimaryKeyRelatedField(queryset=EstadoLotes.objects, write_only=True, source='estadoLote', required=False, allow_null=True)

    situacionLote = SituacionLotesSerializer(read_only=True)
    situacionLote_id = serializers.PrimaryKeyRelatedField(queryset=SituacionLotes.objects, write_only=True, source='situacionLote', required=False, allow_null=True)

    cambio_estado_encomienda = CambioEstadoEncomiendaProfesional2Serializer(read_only=True, many=True)

    documentos_encomiendas = DocumentosEncomiendasSerializer(many=True, required=False, allow_empty=True)
    diasEstimadosEncomienda = DiasEstimadosEncomiendaSerializer(many=True, required=False, allow_empty=True)
    aplicaciones_encomienda = AplicacionesEncomiendaSerializer(many=True, required=False, allow_empty=True)
    cuentacorriente_encomienda = CuentasCorrientesSerializer(many=True, required=False, allow_empty=True)

    nota_ep = NotasSerializer(many=True, required=False, allow_empty=True)

    eventos_calendar_ep = EventosSerializer(read_only=True, many=True)

    alarma = serializers.BooleanField(read_only=True)

    comitente_nombre = serializers.CharField(read_only=True)
    comitente_telefonos = serializers.CharField(read_only=True)
    domicilio = serializers.CharField(read_only=True)
    tipoEncomienda__nombre = serializers.CharField(read_only=True)
    objeto__nombre = serializers.CharField(read_only=True)

    provincia = ProvinciasSerializer(read_only=True)
    provincia_id = serializers.PrimaryKeyRelatedField(queryset=Provincias.objects, required=False, allow_null=True, write_only=True, source='provincia')

    localidad = LocalidadesSerializer(read_only=True)
    localidad_id = serializers.PrimaryKeyRelatedField(queryset=Localidades.objects, required=False, allow_null=True, write_only=True, source='localidad')

    class Meta:
        model = EncomiendaProfesional
        fields = ('id', 'objeto', 'objeto_id', 'fechaIngreso', 'nroOrden', 'antecedente', 'comitente', 'comitente_id', 'gestor', 'gestor_id', 'nroPresupuesto', 'importePresupuesto',
                    'estado', 'jurisdiccion', 'circunscripcion', 'sector', 'fraccion', 'quinta', 'macizo', 
                    'manzana', 'lote', 'parcela', 'estadoLote', 'estadoLote_id', 'situacionLote', 'situacionLote_id', 'escritura', 
                    'cpia', 'observaciones', 'entregado', 'archivoAdjunto', 'archivoAdjunto_url',
                    'calle', 'numero', 'codigoPostal', 'superficieInmuebles', 'cantidadUnidades', 'cambio_estado_encomienda', 'documentos_encomiendas',
                    'tipoEncomienda', 'tipoEncomienda_id', 'eventos_calendar_ep', 'diasEstimadosEncomienda', 'alarma', 'nota_ep', 'aplicaciones_encomienda', 
                    'cuentacorriente_encomienda', 'comitente_nombre', 'comitente_telefonos', 'domicilio', 'tipoEncomienda__nombre', 'objeto__nombre',
                    'provincia', 'provincia_id', 'localidad', 'localidad_id')
        
    def get_archivoAdjunto_url(self, instance):
        if instance.archivoAdjunto != None and instance.archivoAdjunto != "":
            return "expedientes/encomiendaprofesional/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None

class EncomiendaProfesionalEstadoDeudaSerializer(DynamicFieldsModelSerializer):

    archivoAdjunto_url = serializers.SerializerMethodField()

    comitente = ComitentesSerializer(read_only=True)
    comitente_id = serializers.PrimaryKeyRelatedField(queryset=Comitentes.objects, write_only=True, source='comitente')

    tipoEncomienda = TiposDeEncomiendaSerializer(read_only=True)
    tipoEncomienda_id = serializers.PrimaryKeyRelatedField(queryset=TiposDeEncomienda.objects, write_only=True, allow_null=True, source='tipoEncomienda')

    objeto = ObjetosDeTrabajoSerializer(read_only=True)
    objeto_id = serializers.PrimaryKeyRelatedField(queryset=ObjetosDeTrabajo.objects, write_only=True, source='objeto')

    estadoLote = EstadoLotesSerializer(read_only=True)
    estadoLote_id = serializers.PrimaryKeyRelatedField(queryset=EstadoLotes.objects, write_only=True, source='estadoLote', required=False, allow_null=True)

    situacionLote = SituacionLotesSerializer(read_only=True)
    situacionLote_id = serializers.PrimaryKeyRelatedField(queryset=SituacionLotes.objects, write_only=True, source='situacionLote', required=False, allow_null=True)

    cambio_estado_encomienda = CambioEstadoEncomiendaProfesional2Serializer(read_only=True, many=True)

    documentos_encomiendas = DocumentosEncomiendasSerializer(many=True, required=False, allow_empty=True)
    diasEstimadosEncomienda = DiasEstimadosEncomiendaSerializer(many=True, required=False, allow_empty=True)
    aplicaciones_encomienda = AplicacionesEncomiendaSerializer(many=True, required=False, allow_empty=True)
    cuentacorriente_encomienda = CuentasCorrientesSerializer(many=True, required=False, allow_empty=True)

    nota_ep = NotasSerializer(many=True, required=False, allow_empty=True)

    eventos_calendar_ep = EventosSerializer(read_only=True, many=True)

    alarma = serializers.BooleanField(read_only=True)

    estadoDeuda = serializers.FloatField(read_only=True)
    totalAplicado = serializers.FloatField(read_only=True)
    deudaRestante = serializers.FloatField(read_only=True)
    
    class Meta:
        model = EncomiendaProfesional
        fields = ('id', 'objeto', 'objeto_id', 'fechaIngreso', 'nroOrden', 'antecedente', 'comitente', 'comitente_id', 'nroPresupuesto', 'importePresupuesto',
                    'estado', 'jurisdiccion', 'circunscripcion', 'sector', 'fraccion', 'quinta', 'macizo', 
                    'manzana', 'lote', 'parcela', 'estadoLote', 'estadoLote_id', 'situacionLote', 'situacionLote_id', 'escritura', 
                    'cpia', 'observaciones', 'entregado', 'archivoAdjunto', 'archivoAdjunto_url',
                    'calle', 'numero', 'codigoPostal', 'superficieInmuebles', 'cantidadUnidades', 'cambio_estado_encomienda', 'documentos_encomiendas',
                    'tipoEncomienda', 'tipoEncomienda_id', 'eventos_calendar_ep', 'diasEstimadosEncomienda', 'alarma', 'nota_ep', 'aplicaciones_encomienda', 
                    'cuentacorriente_encomienda', 'estadoDeuda', 'totalAplicado', 'deudaRestante')
        
    def get_archivoAdjunto_url(self, instance):
        if instance.archivoAdjunto != None and instance.archivoAdjunto != "":
            return "expedientes/encomiendaprofesional/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None

class EncomiendaProfesionalLiteSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = EncomiendaProfesional
        fields = ('id', 'fechaIngreso', 'nroOrden','estado', 'observaciones',)
        
    def get_archivoAdjunto_url(self, instance):
        if instance.archivoAdjunto != None and instance.archivoAdjunto != "":
            return "expedientes/encomiendaprofesional/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None


class CambioEstadoEncomiendaProfesionalSerializer(DynamicFieldsModelSerializer):

    archivoAdjunto_url = serializers.SerializerMethodField()

    encomienda = EncomiendaProfesionalSerializer(read_only=True)
    encomienda_id = serializers.PrimaryKeyRelatedField(queryset=EncomiendaProfesional.objects, write_only=True, required=False ,source='encomienda')

    importePresupuesto = serializers.FloatField(write_only=True, required=False, allow_null=True)
    class Meta:
        model = CambioEstadoEncomiendaProfesional
        fields = ('id', 'encomienda', 'encomienda_id', 'estadoAnterior', 'estado', 'fecha', 'observaciones', 'archivoAdjunto_url', 'archivoAdjunto', 'importePresupuesto')

    def get_archivoAdjunto_url(self, instance):
        if instance.archivoAdjunto != None and instance.archivoAdjunto != "":
            return "expedientes/encomiendaprofesional/cambioestado/archivoadjunto/" + str(instance.id) + "/"
        else:
            return None


# class DiasEstimadosEncomiendaSerializer(DynamicFieldsModelSerializer):

#     archivoAdjunto_url = serializers.SerializerMethodField()

#     encomienda = EncomiendaProfesionalSerializer(read_only=True)
#     encomienda_id = serializers.PrimaryKeyRelatedField(queryset=EncomiendaProfesional.objects, write_only=True, required=False ,source='encomienda')

#     class Meta:
#         model = DiasEstimadosEncomienda
#         fields = ('id', 'encomienda', 'encomienda_id', 'estado', 'diasEstimados')