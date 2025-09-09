from django.db import models
from django.utils import timezone
from Mails.models import Plantillas
from Expedientes.models import EncomiendaProfesional
from Comitentes.models import Entidades
from django.contrib.postgres.fields import ArrayField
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
        db_column='plantilla_id'
    )
    comitentesentidades = models.ForeignKey(
        Entidades,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='comitentesentidades_id'
    )
    diasestimados = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'visaciones_estadosplantillas'
        verbose_name = 'Estado de Plantilla de Visación'
        verbose_name_plural = 'Estados de Plantillas de Visación'
        ordering = ['numero']

    def __str__(self):
        return f"{self.numero} - {self.nombre}"
    

class VisacionEncomienda(models.Model):
    ESTADO_CHOICES = [
        ('Previa', 'Previa'),
        ('Observada', 'Observada'),
        ('Definitiva', 'Definitiva')
    ]
    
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
    
    fechacaducidad = models.DateField()
    fechaestimacion = models.DateField()
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='Previa'
    )
    lista_correlativos = ArrayField(models.IntegerField(), blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'visaciones_encomiendas'
        verbose_name = 'Visación de Encomienda'
        verbose_name_plural = 'Visaciones de Encomiendas'

    def __str__(self):
        return f"Visación {self.id} - {self.estado}"
    
def get_archivo_visacion(instance, filename): #Cambio de estado
	return 'media/visaciones/{0}/cambioestado/{1}/{2}'.format(instance.visacion_encomienda.id, instance.id, filename)

class ObservacionVisacion(models.Model):
    ESTADO_CHOICES = [
        ('Previa', 'Previa'),
        ('Observada', 'Observada'),
        ('Definitiva', 'Definitiva')
    ]
    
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
        max_length=20,
        choices=ESTADO_CHOICES,
        default='Previa'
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