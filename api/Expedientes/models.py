from django.db import models
from Comitentes.models import Comitentes
from Mails.models import Plantillas
from Geograficas.models import Localidades, Provincias
from django.utils import timezone
from django.contrib.auth.models import User
import uuid

class EstadosEncomienda(models.Model):
    numero = models.IntegerField(default=0) #posicion del estado, id a utilizar
    nombre = models.CharField(max_length=100)
    background = models.CharField(max_length=6)
    texto = models.CharField(max_length=6)
    ordenamiento = models.IntegerField(default=0)
    diasEstimados = models.IntegerField(default=1)

    # Configuración
    permisosNivel1 = models.BooleanField(default=False)
    permisosNivel2 = models.BooleanField(default=False)

    archivoObligatorio = models.BooleanField(default=False)
    labelArchivo = models.CharField(max_length=80, blank=True, null=True) #Label del archivo Siguiente
    dobleArchivo = models.BooleanField(default=False) #Si es tru permite cargar 2 archivos al cambio de estado
    archivoObligatorio2 = models.BooleanField(default=False)
    labelArchivo2 = models.CharField(max_length=80, blank=True, null=True) #Label del archivo Siguiente 2

    proximosEstado = models.ManyToManyField("self", blank=True, null=True, related_name='proximosEstados', symmetrical=False )
    sePuedeAvanzar = models.BooleanField(default=True) #Si es false no se puede avanzar de este estado
    mensajeError = models.CharField(max_length=400, blank=True, null=True) #Mensaje de error si el estado no se puede avanzar
    primerEstado = models.BooleanField(default=False) #Si es true se contara como primer estado, solo tiene que haber uno en True
    editarEncomienda = models.BooleanField(default=False) #Si es true se puede editar la encomienda
    tituloModal = models.CharField(max_length=500, blank=True, null=True)
    anvazaCliente = models.BooleanField(default=False) #Si es True se peude avanzar desde el panel Cliente
    iconoEstado = models.CharField(max_length=50, default='', blank=True, null=True) #Si el cliente puede avanzar se mostrar con este icono el boton

    plantilla = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT) #Plantilla del cambio de estado
    activeMail = models.BooleanField(default=False) #Si es true se manda el email
    mostrarImporte = models.BooleanField(default=False) #Si es true se tendra un campo numerico para agregar importe
    colaborador = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='colaborador_id',
        related_name='estados_encomienda_asignados',
        verbose_name='Colaborador Responsable',
        help_text='Usuario colaborador responsable de esta etapa de encomienda'
    ) 

class TiposDeEncomienda(models.Model):
    nombre = models.CharField(max_length=100)
    abreviatura = models.CharField(max_length=100)

class ObjetosDeTrabajo(models.Model):
    tipoEncomienda = models.ForeignKey(TiposDeEncomienda, null=True, blank=True, on_delete=models.PROTECT)
    nombre = models.CharField(max_length=100)
    abreviatura = models.CharField(max_length=100)

class EstadoLotes(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=500, null=True, blank=True)

class SituacionLotes(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=500, null=True, blank=True)

# No sirve por ahora
def get_archivo_medicion(instance, filename):
	return 'media/expedientes/amojonamientos/{0}/medicion/{1}'.format(instance.id, filename)
    
def get_archivo_encomienda(instance, filename):
	return 'media/expedientes/encomienda/{0}/adjunto/{1}'.format(instance.id, filename)

class EncomiendaProfesional(models.Model):
    TipoJurisdiccion = (
        (1, 'Municipal'),
        (2, 'Provincial'),
    )

    # Expedientes
    TipoEstados = (
        (0, 'Creado'),
        (1, 'Datos Completados'),
        (2, 'Presupuesto Enviado'),
        (3, 'Presupuesto Aceptado'),
        (4, 'Pendiente de Medición'), #Se cargo el croqui 1
        (5, 'Medido'), #Se midio y genero croqui 2
        (6, 'Pendiente envio de certificado CPA'), #Se genera informe firmado
        (7, 'Finalizado'), #Se firma el informe y envia al cliente 
        (8, 'Presupuesto Desestimado'),
    )

    tipoEncomienda = models.ForeignKey(TiposDeEncomienda, null=True, blank=True, on_delete=models.PROTECT)
    objeto = models.ForeignKey(ObjetosDeTrabajo, null=True, blank=True, on_delete=models.PROTECT)
    fechaIngreso = models.DateTimeField(null=True, blank=True)
    nroOrden = models.CharField(max_length=20, null=True, blank=True)
    antecedente = models.CharField(max_length=500, null=True, blank=True)

    comitente = models.ForeignKey(Comitentes, null=True, blank=True, on_delete=models.CASCADE)
    
    # Gestor de la encomienda (técnico responsable)
    gestor = models.ForeignKey(
        Comitentes,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='encomiendas_como_gestor',
        verbose_name='Gestor (Técnico)',
        help_text='Gestor técnico responsable de la encomienda',
        limit_choices_to={'tipo': 'gestor'}
    )

    nroPresupuesto = models.CharField(max_length=20, null=True, blank=True)
    importePresupuesto = models.FloatField(default=0)

    estado = models.IntegerField(
                        choices=TipoEstados,
                        default=1,
                        blank=False,
                        null=False,
                    )

    # Nomenclatura
    jurisdiccion = models.IntegerField(
                        choices=TipoJurisdiccion,
                        default=1,
                        blank=False,
                        null=False,
                    )

    circunscripcion = models.CharField(max_length=200, null=True, blank=True)
    sector = models.CharField(max_length=200, null=True, blank=True)
    fraccion = models.CharField(max_length=200, null=True, blank=True)
    quinta = models.CharField(max_length=200, null=True, blank=True)
    macizo = models.CharField(max_length=200, null=True, blank=True)
    manzana = models.CharField(max_length=200, null=True, blank=True)
    lote = models.CharField(max_length=200, null=True, blank=True)
    parcela = models.CharField(max_length=200, null=True, blank=True)

    estadoLote = models.ForeignKey(EstadoLotes, null=True, blank=True, on_delete=models.PROTECT)
    situacionLote = models.ForeignKey(SituacionLotes, null=True, blank=True, on_delete=models.PROTECT)

    #otros
    escritura = models.CharField(max_length=300, null=True, blank=True)
    cpia = models.BooleanField(default=False)
    observaciones = models.TextField(null=True, blank=True)
    entregado = models.CharField(max_length=300, null=True, blank=True)

    #Archivo Adjunto
    archivoAdjunto = models.FileField(upload_to=get_archivo_encomienda, null=True, blank=True)

    #Domicilio del inmueble
    calle = models.CharField(max_length=200, null=True, blank=True)
    numero = models.CharField(max_length=10, null=True, blank=True)
    codigoPostal = models.CharField(max_length=6, null=True, blank=True)
    provincia = models.ForeignKey(Provincias, null=True, blank=True, on_delete=models.PROTECT)
    localidad = models.ForeignKey(Localidades, null=True, blank=True, on_delete=models.PROTECT)

    #Otros
    superficieInmuebles = models.CharField(max_length=200, null=True, blank=True)
    cantidadUnidades = models.IntegerField(default=0) 

# Dias estimados de cada estado por encomienda
class DiasEstimadosEncomienda(models.Model):
    TipoEstados = (
        (0, 'Creado'),
        (1, 'Datos Completados'),
        (2, 'Presupuesto Enviado'),
        (3, 'Presupuesto Aceptado'),
        (4, 'Pendiente de Medición'), #Se cargo el croqui 1 (Borrador)
        (5, 'Medido'), #Se midio y genero croqui 2 (Medido)
        (6, 'Pendiente envio de certificado CPA'), #Se genera informe firmado
        (7, 'Finalizado'), #Se envia al cliente
        (8, 'Presupuesto Desestimado'),
    )

    encomienda = models.ForeignKey(EncomiendaProfesional, on_delete=models.CASCADE, related_name='diasEstimadosEncomienda')
    estado = models.IntegerField(
                        choices=TipoEstados,
                        default=1,
                        blank=False,
                        null=False,
                    )
    diasEstimados = models.IntegerField(default=1)
    habilitado = models.BooleanField(default=True)

def get_archivo_ceencomienda(instance, filename): #Cambio de estado
	return 'media/expedientes/encomienda/{0}/cambioestado/{1}/{2}'.format(instance.encomienda.id, instance.id, filename)

class CambioEstadoEncomiendaProfesional(models.Model): #Visados
    TipoEstados = (
        (0, 'Creado'),
        (1, 'Datos Completados'),
        (2, 'Presupuesto Enviado'),
        (3, 'Presupuesto Aceptado'),
        (4, 'Pendiente de Medición'), #Se cargo el croqui 1 (Borrador)
        (5, 'Medido'), #Se midio y genero croqui 2 (Medido)
        (6, 'Pendiente envio de certificado CPA'), #Se genera informe firmado
        (7, 'Finalizado'), #Se envia al cliente
        (8, 'Presupuesto Desestimado'),
    )

    encomienda = models.ForeignKey(EncomiendaProfesional, on_delete=models.CASCADE, related_name='cambio_estado_encomienda')
    estadoAnterior = models.IntegerField(
                        choices=TipoEstados,
                        default=1,
                        blank=False,
                        null=False,
                    )
    estado = models.IntegerField(
                        choices=TipoEstados,
                        default=1,
                        blank=False,
                        null=False,
                    )
    fecha = models.DateTimeField(default=timezone.now)
    observaciones = models.TextField(null=True, blank=True)
    archivoAdjunto = models.FileField(upload_to=get_archivo_ceencomienda, null=True, blank=True)
    archivoAdjunto2 = models.FileField(upload_to=get_archivo_ceencomienda, null=True, blank=True)

def get_documentoencomienda_path(instance, filename):
	return 'media/expedientes/encomienda/{0}/documentos/{1}'.format(instance.encomienda_id, filename)

class DocumentosEncomiendas(models.Model):
	encomienda = models.ForeignKey(EncomiendaProfesional, on_delete=models.CASCADE, related_name='documentos_encomiendas')
	archivo = models.FileField(upload_to=get_documentoencomienda_path, blank=True, null=True)
	key = models.UUIDField(default=uuid.uuid4, editable=False)
