from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from .models import VisacionEncomienda, VisacionesEstadosPlantillas, ControlEstado
from Expedientes.models import EncomiendaProfesional, EstadosEncomienda


class TipoNotificacion(models.TextChoices):
    CAMBIO_ESTADO_VISACION = 'cambio_estado_visacion', 'Cambio de Estado de Visación'
    CAMBIO_ETAPA_ENCOMIENDA = 'cambio_etapa_encomienda', 'Cambio de Etapa de Encomienda'
    VENCIMIENTO_VISACION = 'vencimiento_visacion', 'Vencimiento de Visación'
    CADUCIDAD_VISACION = 'caducidad_visacion', 'Caducidad de Visación'


class EstadoNotificacion(models.TextChoices):
    PENDIENTE = 'pendiente', 'Pendiente'
    ENVIADA = 'enviada', 'Enviada'
    LEIDA = 'leida', 'Leída'
    ERROR = 'error', 'Error'


class Notificacion(models.Model):
    """
    Modelo para gestionar notificaciones del sistema
    """
    usuario_destinatario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notificaciones_recibidas',
        verbose_name='Usuario Destinatario'
    )
    
    tipo = models.CharField(
        max_length=50,
        choices=TipoNotificacion.choices,
        verbose_name='Tipo de Notificación'
    )
    
    titulo = models.CharField(
        max_length=200,
        verbose_name='Título'
    )
    
    mensaje = models.TextField(
        verbose_name='Mensaje'
    )
    
    estado = models.CharField(
        max_length=20,
        choices=EstadoNotificacion.choices,
        default=EstadoNotificacion.PENDIENTE,
        verbose_name='Estado'
    )
    
    # Referencias opcionales a los objetos relacionados
    visacion_encomienda = models.ForeignKey(
        VisacionEncomienda,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notificaciones'
    )
    
    encomienda_profesional = models.ForeignKey(
        EncomiendaProfesional,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notificaciones'
    )
    
    estado_plantilla = models.ForeignKey(
        VisacionesEstadosPlantillas,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notificaciones'
    )
    
    estado_encomienda = models.ForeignKey(
        EstadosEncomienda,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notificaciones'
    )
    
    # Metadatos adicionales en formato JSON
    metadatos = models.JSONField(
        default=dict,
        blank=True,
        help_text='Información adicional sobre la notificación'
    )
    
    # Timestamps
    fecha_creacion = models.DateTimeField(
        default=timezone.now,
        verbose_name='Fecha de Creación'
    )
    
    fecha_envio = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Envío'
    )
    
    fecha_lectura = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Lectura'
    )
    
    # URL de acción (opcional)
    url_accion = models.URLField(
        max_length=500,
        null=True,
        blank=True,
        verbose_name='URL de Acción',
        help_text='URL a la que dirigir al usuario al hacer clic en la notificación'
    )

    class Meta:
        db_table = 'notificaciones'
        verbose_name = 'Notificación'
        verbose_name_plural = 'Notificaciones'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['usuario_destinatario', 'estado']),
            models.Index(fields=['tipo', 'fecha_creacion']),
        ]

    def __str__(self):
        return f"{self.titulo} - {self.usuario_destinatario.username}"

    def marcar_como_enviada(self):
        """Marca la notificación como enviada"""
        self.estado = EstadoNotificacion.ENVIADA
        self.fecha_envio = timezone.now()
        self.save(update_fields=['estado', 'fecha_envio'])

    def marcar_como_leida(self):
        """Marca la notificación como leída"""
        self.estado = EstadoNotificacion.LEIDA
        self.fecha_lectura = timezone.now()
        self.save(update_fields=['estado', 'fecha_lectura'])

    def marcar_como_error(self):
        """Marca la notificación con error"""
        self.estado = EstadoNotificacion.ERROR
        self.save(update_fields=['estado'])


class ConfiguracionNotificacion(models.Model):
    """
    Configuración de notificaciones por usuario
    """
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='configuracion_notificaciones'
    )
    
    # Configuraciones por tipo de notificación
    notificar_cambio_estado_visacion = models.BooleanField(
        default=True,
        verbose_name='Notificar Cambios de Estado de Visación'
    )
    
    notificar_cambio_etapa_encomienda = models.BooleanField(
        default=True,
        verbose_name='Notificar Cambios de Etapa de Encomienda'
    )
    
    notificar_vencimientos = models.BooleanField(
        default=True,
        verbose_name='Notificar Vencimientos'
    )
    
    notificar_caducidades = models.BooleanField(
        default=True,
        verbose_name='Notificar Caducidades'
    )
    
    # Canales de notificación
    notificar_por_email = models.BooleanField(
        default=True,
        verbose_name='Notificar por Email'
    )
    
    notificar_en_sistema = models.BooleanField(
        default=True,
        verbose_name='Notificar en Sistema'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'configuracion_notificaciones'
        verbose_name = 'Configuración de Notificación'
        verbose_name_plural = 'Configuraciones de Notificaciones'

    def __str__(self):
        return f"Configuración de {self.usuario.username}"