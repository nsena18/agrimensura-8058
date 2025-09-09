from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string
from django.urls import reverse
from .models_notificaciones import Notificacion, TipoNotificacion, EstadoNotificacion, ConfiguracionNotificacion
from .models import VisacionEncomienda, VisacionesEstadosPlantillas, ControlEstado
from Expedientes.models import EncomiendaProfesional, EstadosEncomienda
import logging

logger = logging.getLogger(__name__)


class ServicioNotificaciones:
    """
    Servicio para gestionar notificaciones del sistema
    """
    
    @staticmethod
    def crear_notificacion(
        usuario_destinatario,
        tipo,
        titulo,
        mensaje,
        visacion_encomienda=None,
        encomienda_profesional=None,
        estado_plantilla=None,
        estado_encomienda=None,
        url_accion=None,
        metadatos=None
    ):
        """
        Crea una nueva notificación
        """
        try:
            notificacion = Notificacion.objects.create(
                usuario_destinatario=usuario_destinatario,
                tipo=tipo,
                titulo=titulo,
                mensaje=mensaje,
                visacion_encomienda=visacion_encomienda,
                encomienda_profesional=encomienda_profesional,
                estado_plantilla=estado_plantilla,
                estado_encomienda=estado_encomienda,
                url_accion=url_accion,
                metadatos=metadatos or {}
            )
            
            # Enviar notificación según configuración del usuario
            ServicioNotificaciones._procesar_envio_notificacion(notificacion)
            
            return notificacion
            
        except Exception as e:
            logger.error(f"Error creando notificación: {str(e)}")
            return None
    
    @staticmethod
    def _procesar_envio_notificacion(notificacion):
        """
        Procesa el envío de la notificación según la configuración del usuario
        """
        try:
            config = ServicioNotificaciones._obtener_configuracion_usuario(
                notificacion.usuario_destinatario
            )
            
            # Verificar si debe notificar según el tipo
            debe_notificar = ServicioNotificaciones._debe_notificar_tipo(
                config, notificacion.tipo
            )
            
            if not debe_notificar:
                notificacion.estado = EstadoNotificacion.ENVIADA
                notificacion.fecha_envio = timezone.now()
                notificacion.save()
                return
            
            # Enviar por email si está configurado
            if config.notificar_por_email:
                ServicioNotificaciones._enviar_email(notificacion)
            
            # Marcar como enviada
            notificacion.marcar_como_enviada()
            
        except Exception as e:
            logger.error(f"Error procesando envío de notificación {notificacion.id}: {str(e)}")
            notificacion.marcar_como_error()
    
    @staticmethod
    def _obtener_configuracion_usuario(usuario):
        """
        Obtiene o crea la configuración de notificaciones del usuario
        """
        config, created = ConfiguracionNotificacion.objects.get_or_create(
            usuario=usuario,
            defaults={
                'notificar_cambio_estado_visacion': True,
                'notificar_cambio_etapa_encomienda': True,
                'notificar_vencimientos': True,
                'notificar_caducidades': True,
                'notificar_por_email': True,
                'notificar_en_sistema': True,
            }
        )
        return config
    
    @staticmethod
    def _debe_notificar_tipo(config, tipo_notificacion):
        """
        Verifica si debe notificar según el tipo y configuración del usuario
        """
        tipo_config_map = {
            TipoNotificacion.CAMBIO_ESTADO_VISACION: config.notificar_cambio_estado_visacion,
            TipoNotificacion.CAMBIO_ETAPA_ENCOMIENDA: config.notificar_cambio_etapa_encomienda,
            TipoNotificacion.VENCIMIENTO_VISACION: config.notificar_vencimientos,
            TipoNotificacion.CADUCIDAD_VISACION: config.notificar_caducidades,
        }
        
        return tipo_config_map.get(tipo_notificacion, True)
    
    @staticmethod
    def _enviar_email(notificacion):
        """
        Envía la notificación por email
        """
        try:
            usuario = notificacion.usuario_destinatario
            
            if not usuario.email:
                logger.warning(f"Usuario {usuario.username} no tiene email configurado")
                return
            
            # Preparar contexto para el template
            contexto = {
                'usuario': usuario,
                'notificacion': notificacion,
                'titulo': notificacion.titulo,
                'mensaje': notificacion.mensaje,
                'url_accion': notificacion.url_accion,
                'fecha': notificacion.fecha_creacion,
            }
            
            # Renderizar el template de email
            asunto = f"[Agrimensura] {notificacion.titulo}"
            mensaje_html = render_to_string('emails/notificacion.html', contexto)
            mensaje_texto = render_to_string('emails/notificacion.txt', contexto)
            
            # Enviar email
            send_mail(
                subject=asunto,
                message=mensaje_texto,
                html_message=mensaje_html,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[usuario.email],
                fail_silently=False,
            )
            
            logger.info(f"Email enviado a {usuario.email} para notificación {notificacion.id}")
            
        except Exception as e:
            logger.error(f"Error enviando email para notificación {notificacion.id}: {str(e)}")
            raise
    
    @staticmethod
    def notificar_cambio_estado_visacion(visacion_encomienda, estado_anterior, estado_nuevo):
        """
        Notifica cuando cambia el estado de una visación
        """
        try:
            # Obtener el colaborador del nuevo estado
            colaborador = estado_nuevo.colaborador
            
            if not colaborador:
                logger.info(f"Estado {estado_nuevo.nombre} no tiene colaborador asignado")
                return
            
            # Crear título y mensaje
            titulo = f"Nueva Visación Asignada - {estado_nuevo.nombre}"
            mensaje = (
                f"Se le ha asignado una nueva visación en estado '{estado_nuevo.nombre}'. "
                f"Encomienda: {visacion_encomienda.encomiendaprofesional.nroOrden or 'Sin número'} "
                f"- {visacion_encomienda.encomiendaprofesional.comitente.nombre if visacion_encomienda.encomiendaprofesional.comitente else 'Sin comitente'}"
            )
            
            # URL de acción (opcional)
            url_accion = f"/visaciones/encomienda/{visacion_encomienda.id}/"
            
            # Metadatos adicionales
            metadatos = {
                'estado_anterior_id': estado_anterior.id if estado_anterior else None,
                'estado_anterior_nombre': estado_anterior.nombre if estado_anterior else None,
                'estado_nuevo_id': estado_nuevo.id,
                'estado_nuevo_nombre': estado_nuevo.nombre,
                'encomienda_id': visacion_encomienda.encomiendaprofesional.id,
                'encomienda_numero': visacion_encomienda.encomiendaprofesional.nroOrden,
            }
            
            # Crear notificación
            return ServicioNotificaciones.crear_notificacion(
                usuario_destinatario=colaborador,
                tipo=TipoNotificacion.CAMBIO_ESTADO_VISACION,
                titulo=titulo,
                mensaje=mensaje,
                visacion_encomienda=visacion_encomienda,
                estado_plantilla=estado_nuevo,
                url_accion=url_accion,
                metadatos=metadatos
            )
            
        except Exception as e:
            logger.error(f"Error notificando cambio de estado de visación: {str(e)}")
            return None
    
    @staticmethod
    def notificar_cambio_etapa_encomienda(encomienda, etapa_anterior, etapa_nueva):
        """
        Notifica cuando cambia la etapa de una encomienda
        """
        try:
            # Obtener el colaborador de la nueva etapa
            colaborador = etapa_nueva.colaborador
            
            if not colaborador:
                logger.info(f"Etapa {etapa_nueva.nombre} no tiene colaborador asignado")
                return
            
            # Crear título y mensaje
            titulo = f"Nueva Encomienda Asignada - {etapa_nueva.nombre}"
            mensaje = (
                f"Se le ha asignado una nueva encomienda en etapa '{etapa_nueva.nombre}'. "
                f"Encomienda: {encomienda.nroOrden or 'Sin número'} "
                f"- {encomienda.comitente.nombre if encomienda.comitente else 'Sin comitente'}"
            )
            
            # URL de acción (opcional)
            url_accion = f"/expedientes/encomienda/{encomienda.id}/"
            
            # Metadatos adicionales
            metadatos = {
                'etapa_anterior_id': etapa_anterior.id if etapa_anterior else None,
                'etapa_anterior_nombre': etapa_anterior.nombre if etapa_anterior else None,
                'etapa_nueva_id': etapa_nueva.id,
                'etapa_nueva_nombre': etapa_nueva.nombre,
                'encomienda_id': encomienda.id,
                'encomienda_numero': encomienda.nroOrden,
            }
            
            # Crear notificación
            return ServicioNotificaciones.crear_notificacion(
                usuario_destinatario=colaborador,
                tipo=TipoNotificacion.CAMBIO_ETAPA_ENCOMIENDA,
                titulo=titulo,
                mensaje=mensaje,
                encomienda_profesional=encomienda,
                estado_encomienda=etapa_nueva,
                url_accion=url_accion,
                metadatos=metadatos
            )
            
        except Exception as e:
            logger.error(f"Error notificando cambio de etapa de encomienda: {str(e)}")
            return None
    
    @staticmethod
    def obtener_notificaciones_usuario(usuario, solo_no_leidas=False, limite=50):
        """
        Obtiene las notificaciones de un usuario
        """
        queryset = Notificacion.objects.filter(usuario_destinatario=usuario)
        
        if solo_no_leidas:
            queryset = queryset.exclude(estado=EstadoNotificacion.LEIDA)
        
        return queryset.order_by('-fecha_creacion')[:limite]
    
    @staticmethod
    def marcar_como_leida(notificacion_id, usuario):
        """
        Marca una notificación como leída
        """
        try:
            notificacion = Notificacion.objects.get(
                id=notificacion_id,
                usuario_destinatario=usuario
            )
            notificacion.marcar_como_leida()
            return True
        except Notificacion.DoesNotExist:
            return False
    
    @staticmethod
    def marcar_todas_como_leidas(usuario):
        """
        Marca todas las notificaciones de un usuario como leídas
        """
        return Notificacion.objects.filter(
            usuario_destinatario=usuario,
            estado__in=[EstadoNotificacion.PENDIENTE, EstadoNotificacion.ENVIADA]
        ).update(
            estado=EstadoNotificacion.LEIDA,
            fecha_lectura=timezone.now()
        )
    
    @staticmethod
    def contar_no_leidas(usuario):
        """
        Cuenta las notificaciones no leídas de un usuario
        """
        return Notificacion.objects.filter(
            usuario_destinatario=usuario,
            estado__in=[EstadoNotificacion.PENDIENTE, EstadoNotificacion.ENVIADA]
        ).count()