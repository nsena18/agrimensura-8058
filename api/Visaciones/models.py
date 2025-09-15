from Comitentes.models import Entidades
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from Expedientes.models import EncomiendaProfesional
from Mails.models import Plantillas
from django.contrib.auth.models import User


#NOT USE
class VisacionPrecargada(models.Model):
    titulo = models.CharField(max_length=200)
    nombreorganismo = models.CharField(max_length=200, blank=True, null=True)
    correoorganismo1 = models.EmailField(max_length=100, blank=True, null=True)
    correoorganismo2 = models.EmailField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)  # Se asigna la fecha al crear
    updated_at = models.DateTimeField(auto_now=True)  # Se actualiza en cada modificación

    class Meta:
        db_table = "visaciones_precargada"  # Para que coincida con la tabla en PostgreSQL
        verbose_name = 'Visacion Precargada'
        verbose_name_plural ="Visaciones Precargada"

class VisacionesEstadosPlantillas(models.Model):
    id = models.AutoField(primary_key=True)
    numero = models.IntegerField()
    nombre = models.CharField(max_length=200)
    background = models.CharField(max_length=6)
    texto = models.CharField(max_length=6)
    archivoobligatorio = models.BooleanField(default=False)
    labelarchivo = models.CharField(max_length=50)
    titulomodal = models.CharField(max_length=200)
    avanzacliente = models.BooleanField(default=False)
    activemail = models.BooleanField(default=False)
    plantilla = models.ForeignKey(
        Plantillas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='plantilla_id',
        related_name='estados_plantillas'
    )
    comitentesentidades = models.ForeignKey(
        Entidades,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='comitentesentidades_id'
    )
    diasestimados = models.IntegerField(null=True, blank=True)
    diascaducidad = models.IntegerField(null=True, blank=True, default=365,)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    listaestadosid = ArrayField(models.IntegerField(), blank=True, null=True)
    vencimiento_notificacion_entidad_active = models.BooleanField(default=False, blank=True)
    vencimiento_plantilla_id = models.ForeignKey(
        Plantillas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='vencimiento_plantilla_id',
        related_name='estados_vencimiento'
    )
    caducidad_notificacion_interno_active = models.BooleanField(default=False)
    caducidad_plantilla_id = models.ForeignKey(
        Plantillas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='caducidad_plantilla_id',
        related_name='estados_caducidad'
    )
    caducidad_dias_previos = models.IntegerField(default=0, null=True, blank=True)
    colaborador = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='colaborador_id',
        related_name='estados_plantillas_asignadas',
        verbose_name='Colaborador Responsable',
        help_text='Usuario colaborador responsable de este estado'
    )

    class Meta:
        db_table = 'visaciones_estadosplantillas'
        verbose_name = 'Estado de Plantilla de Visación'
        verbose_name_plural = 'Estados de Plantillas de Visación'
        ordering = ['numero']

    def __str__(self):
        return f"{self.numero} - {self.nombre}"

class ControlEstado(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nombre del estado",
        help_text="Nombre descriptivo del estado"
    )

    numero = models.IntegerField(
        validators=[MinValueValidator(0)],
        unique=True,
        verbose_name="Número de estado",
        help_text="Número identificador del estado (debe ser 0 o positivo)"
    )

    es_ultimo = models.BooleanField(
        default=False,
        verbose_name="¿Es último estado?",
        help_text="Indica si es el último estado posible"
    )

    color_texto = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="Color de texto",
        help_text="Color del texto para representación visual (formato CSS)"
    )

    color_fondo = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="Color de fondo",
        help_text="Color de fondo para representación visual (formato CSS)"
    )
    
    colaborador = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='colaborador_id',
        related_name='control_estados_asignados',
        verbose_name='Colaborador Responsable',
        help_text='Usuario colaborador responsable de este estado'
    )

    class Meta:
        db_table = 'controlestados'
        verbose_name = 'Control de Estado'
        verbose_name_plural = 'Controles de Estado'
        ordering = ['id']
        # Estas constraints adicionales se agregarán en Django 2.2+
        constraints = [
            models.CheckConstraint(
                check=models.Q(numero__gte=0),
                name='chk_numero_positivo'
            ),
        ]

    def __str__(self):
        return f"{self.numero} - {self.nombre}"

    def colorear_texto(self):
        if self.color_texto:
            return f"color: {self.color_texto};"
        return ""

    def colorear_fondo(self):
        if self.color_fondo:
            return f"background-color: {self.color_fondo};"
        return ""

class VisacionEncomienda(models.Model):

    estadosplantillas = models.ForeignKey(
       VisacionesEstadosPlantillas,
        on_delete=models.CASCADE,
        db_column='estadosplantillas_id'
    )

    encomiendaprofesional = models.ForeignKey(
       EncomiendaProfesional,
        on_delete=models.CASCADE,
        db_column='encomiendaprofesional_id'
    )

    controlestados = models.ForeignKey(
        ControlEstado,
        on_delete=models.CASCADE,
        db_column='estado_id'
    )
    nro_expediente = models.CharField(max_length=255, default=None, blank=True, null=True, )
    fechacaducidad = models.DateField(null=True, blank=True)
    fechaestimacion = models.DateField(null=True, blank=True)
    """  estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='Previa'
    ) """
    lista_correlativos = ArrayField(models.IntegerField(), blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'visaciones_encomiendas'
        verbose_name = 'Visación de Encomienda'
        verbose_name_plural = 'Visaciones de Encomiendas'



def get_archivo_visacion(instance, filename): #Cambio de estado
	return 'media/visaciones/{0}/cambioestado/{1}/{2}'.format(instance.visacion_encomienda.id, instance.id, filename)

class ObservacionVisacion(models.Model):

    visacion_encomienda = models.ForeignKey(
        VisacionEncomienda,
        on_delete=models.CASCADE,
        db_column='visacionesencomiendas_id',
        related_name='observaciones'  # Permite acceder a las observaciones desde la visación
    )

    fecharegistrada = models.DateField()
    observaciones = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        default=None
    )
    archivo = models.FileField(upload_to=get_archivo_visacion, null=True, blank=True)
    estado = models.CharField(
        max_length=100,
        default=''
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'visaciones_observaciones'
        verbose_name = 'Observación de Visación'
        verbose_name_plural = 'Observaciones de Visaciones'
        ordering = ['-fecharegistrada']

    def __str__(self):
        return f"Obs. Visación {self.visacion_encomienda.id} - {self.fecharegistrada}"


class AgrupacionVisaciones(models.Model):
    nombre_grupo = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'agrupacion_visaciones'
        verbose_name = 'Agrupación de Visaciones'
        verbose_name_plural = 'Agrupaciones de Visaciones'

    def __str__(self):
        return self.nombre_grupo

class AgrupacionVisacionesVisacionesEncomiendas(models.Model):
    agrupacion_visaciones = models.ForeignKey(
        AgrupacionVisaciones,
        on_delete=models.CASCADE,
        db_column='agrupacion_visaciones_id',
        related_name='visaciones_relacionadas'
    )
    visaciones_encomiendas = models.ForeignKey(
        VisacionesEstadosPlantillas,
        on_delete=models.CASCADE,
        db_column='visaciones_encomiendas_id'
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'agrupacion_visaciones_visaciones_encomiendas'
        verbose_name = 'Relación Agrupación-Visación'
        verbose_name_plural = 'Relaciones Agrupación-Visaciones'
        unique_together = ('agrupacion_visaciones', 'visaciones_encomiendas')

    def __str__(self):
        return f"{self.agrupacion_visaciones} - {self.visaciones_encomiendas}"

