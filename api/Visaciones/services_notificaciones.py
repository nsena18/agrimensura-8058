from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string
from django.urls import reverse
from datetime import datetime
from .models_notificaciones import Notificacion, TipoNotificacion, EstadoNotificacion, ConfiguracionNotificacion
from .models import VisacionEncomienda, VisacionesEstadosPlantillas, ControlEstado
from Expedientes.models import EncomiendaProfesional, EstadosEncomienda
import logging

logger = logging.getLogger(__name__)

# Constantes
FORMATO_FECHA_DIA_MES_ANO = '%d/%m/%Y'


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
        config, _ = ConfiguracionNotificacion.objects.get_or_create(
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
            
            # Verificar si es una notificación de caducidad con plantilla personalizada
            plantilla_correo_id = None
            if (notificacion.tipo == TipoNotificacion.CADUCIDAD_VISACION and 
                notificacion.metadatos and 
                'plantilla_correo_id' in notificacion.metadatos):
                plantilla_correo_id = notificacion.metadatos.get('plantilla_correo_id')
            
            if plantilla_correo_id:
                # Usar plantilla personalizada de correo para caducidad
                ServicioNotificaciones._enviar_email_plantilla_personalizada(notificacion, plantilla_correo_id)
            else:
                # Usar plantilla estándar del sistema
                ServicioNotificaciones._enviar_email_estandar(notificacion)
            
        except Exception as e:
            logger.error(f"Error enviando email para notificación {notificacion.id}: {str(e)}")
            raise
    
    @staticmethod
    def _enviar_email_estandar(notificacion):
        """
        Envía email usando la plantilla estándar del sistema
        """
        usuario = notificacion.usuario_destinatario
        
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
        
        logger.info(f"Email estándar enviado a {usuario.email} para notificación {notificacion.id}")
    
    @staticmethod
    def _enviar_email_plantilla_personalizada(notificacion, plantilla_correo_id):
        """
        Envía email usando la plantilla personalizada configurada en la visación
        """
        from Mails.models import Plantillas
        from Mails.functions import RellenarPlantilla
        
        usuario = notificacion.usuario_destinatario
        
        try:
            # Obtener la plantilla de correo
            plantilla_correo = Plantillas.objects.get(id=plantilla_correo_id)
            
            # Preparar datos para la plantilla personalizada
            dict_plantilla = {
                'nombre': f"{usuario.first_name} {usuario.last_name}".strip() or usuario.username,
                'usuario': usuario.username,
                'titulo': notificacion.titulo,
                'mensaje': notificacion.mensaje,
                'fecha': notificacion.fecha_creacion.strftime('%d/%m/%Y %H:%M'),
            }
            
            # Agregar metadatos específicos de la visación si están disponibles
            if notificacion.metadatos:
                # Datos específicos de caducidad
                if 'dias_restantes' in notificacion.metadatos:
                    dict_plantilla['dias_restantes'] = notificacion.metadatos['dias_restantes']
                if 'fecha_caducidad' in notificacion.metadatos:
                    from datetime import datetime
                    fecha_caducidad = datetime.fromisoformat(notificacion.metadatos['fecha_caducidad']).date()
                    dict_plantilla['fecha_caducidad'] = fecha_caducidad.strftime(FORMATO_FECHA_DIA_MES_ANO)
                if 'plantilla_visacion_nombre' in notificacion.metadatos:
                    dict_plantilla['plantilla_visacion'] = notificacion.metadatos['plantilla_visacion_nombre']
                if 'encomienda_numero' in notificacion.metadatos:
                    dict_plantilla['nro_orden'] = notificacion.metadatos['encomienda_numero']
                if 'nro_expediente' in notificacion.metadatos:
                    dict_plantilla['nro_expediente'] = notificacion.metadatos['nro_expediente']
                
                # Datos adicionales de la encomienda y comitente
                if notificacion.visacion_encomienda:
                    encomienda = notificacion.visacion_encomienda.encomiendaprofesional
                    if encomienda and encomienda.comitente:
                        dict_plantilla['comitente_nombre'] = f"{encomienda.comitente.apellido} {encomienda.comitente.nombre}"
                    if notificacion.visacion_encomienda.controlestados:
                        dict_plantilla['estado_actual'] = notificacion.visacion_encomienda.controlestados.nombre
                    
                    # Datos de fechas
                    fecha_hoy = datetime.now().date()
                    dict_plantilla['fecha_hoy'] = fecha_hoy.strftime(FORMATO_FECHA_DIA_MES_ANO)
                    
                    if notificacion.visacion_encomienda.fechaestimacion:
                        dict_plantilla['fecha_estimacion'] = notificacion.visacion_encomienda.fechaestimacion.strftime(FORMATO_FECHA_DIA_MES_ANO)
                        if notificacion.visacion_encomienda.fechaestimacion < fecha_hoy:
                            dict_plantilla['dias_retraso'] = (fecha_hoy - notificacion.visacion_encomienda.fechaestimacion).days
                        else:
                            dict_plantilla['dias_retraso'] = 0
            
            # Renderizar la plantilla HTML con los datos
            contenido_html = RellenarPlantilla(plantilla_correo, dict_plantilla)
            
            # Obtener el asunto de la plantilla o usar uno por defecto
            asunto = plantilla_correo.asunto if hasattr(plantilla_correo, 'asunto') and plantilla_correo.asunto else f"[Agrimensura] {notificacion.titulo}"
            
            # Enviar email con la plantilla personalizada
            send_mail(
                subject=asunto,
                message=notificacion.mensaje,  # Texto plano como fallback
                html_message=contenido_html,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[usuario.email],
                fail_silently=False,
            )
            
            logger.info(f"Email con plantilla personalizada enviado a {usuario.email} para notificación {notificacion.id}")
            
        except Plantillas.DoesNotExist:
            logger.warning(f"Plantilla de correo {plantilla_correo_id} no encontrada. Usando plantilla estándar.")
            ServicioNotificaciones._enviar_email_estandar(notificacion)
        except Exception as e:
            logger.error(f"Error con plantilla personalizada: {str(e)}. Usando plantilla estándar.")
            ServicioNotificaciones._enviar_email_estandar(notificacion)
    
    @staticmethod
    def notificar_cambio_estado_visacion(visacion_encomienda, estado_anterior, estado_nuevo):
        """
        Notifica cuando cambia el estado de una visación
        Envía notificación a la entidad configurada en la plantilla de visación
        """
        try:
            plantilla_visacion = visacion_encomienda.estadosplantillas
            
            # ✅ NOTIFICAR A LA ENTIDAD (no al colaborador)
            entidad_destinataria = plantilla_visacion.comitentesentidades
            
            if not entidad_destinataria or not entidad_destinataria.email:
                logger.info(f"Plantilla {plantilla_visacion.nombre} no tiene entidad destinataria con email configurado")
                return
            
            # ✅ VERIFICAR SI ESTÁ ACTIVA LA NOTIFICACIÓN
            if not plantilla_visacion.activemail:
                logger.info(f"Notificaciones de cambio de estado desactivadas para plantilla {plantilla_visacion.nombre}")
                return
                
            # ✅ VERIFICAR SI TIENE PLANTILLA DE CORREO CONFIGURADA
            if not plantilla_visacion.plantilla:
                logger.warning(f"Plantilla {plantilla_visacion.nombre} no tiene template de email configurado")
                # Enviar notificación estándar sin template personalizado
                return ServicioNotificaciones._enviar_notificacion_entidad_estandar(
                    visacion_encomienda, estado_anterior, estado_nuevo, entidad_destinataria
                )
            
            # ✅ ENVIAR CON TEMPLATE PERSONALIZADO
            return ServicioNotificaciones._enviar_notificacion_entidad_con_template(
                visacion_encomienda, estado_anterior, estado_nuevo, entidad_destinataria, plantilla_visacion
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
    
    @staticmethod
    def notificar_caducidad_visaciones():
        """
        Notifica a los usuarios con permisos sobre visaciones próximas a caducar
        según la configuración de días previos en cada plantilla
        """
        from django.contrib.auth.models import User
        from django.db import connection
        from django.utils import timezone
        from datetime import datetime
        import logging
        
        logger = logging.getLogger(__name__)
        
        try:
            # Obtener usuarios con permiso visaciones_notification
            usuarios_con_permiso = ServicioNotificaciones._obtener_usuarios_con_permiso_notificaciones()
            
            if not usuarios_con_permiso:
                logger.info("No se encontraron usuarios con permiso visaciones_notification")
                return
            
            # Obtener visaciones próximas a caducar
            fecha_hoy = datetime.now().date()
            
            visaciones_por_caducar = VisacionEncomienda.objects.filter(
                fechacaducidad__gt=fecha_hoy,
                estadosplantillas__caducidad_notificacion_interno_active=True,
                estadosplantillas__caducidad_plantilla_id__isnull=False,
                estadosplantillas__caducidad_dias_previos__isnull=False
            ).select_related(
                'estadosplantillas',
                'estadosplantillas__caducidad_plantilla_id',
                'encomiendaprofesional__comitente',
                'controlestados'
            )
            
            logger.info(f"Se encontraron {visaciones_por_caducar.count()} visaciones próximas a caducar")
            
            notificaciones_enviadas = 0
            
            for visacion_item in visaciones_por_caducar:
                plantilla_visacion = visacion_item.estadosplantillas
                
                # Calcular días restantes hasta caducidad
                dias_restantes = (visacion_item.fechacaducidad - fecha_hoy).days
                dias_previos_configurados = plantilla_visacion.caducidad_dias_previos or 0
                
                # Solo notificar si coincide con los días previos configurados
                if dias_restantes != dias_previos_configurados:
                    continue
                
                logger.info(f"Notificando caducidad para visación {visacion_item.id} - {dias_restantes} días restantes")
                
                # Preparar datos para el mensaje
                encomienda = visacion_item.encomiendaprofesional
                comitente_nombre = ""
                if encomienda.comitente:
                    comitente_nombre = f"{encomienda.comitente.apellido} {encomienda.comitente.nombre}"
                
                titulo = f"Visación próxima a caducar - {plantilla_visacion.nombre}"
                mensaje = (
                    f"La visación en estado '{plantilla_visacion.nombre}' está próxima a caducar en {dias_restantes} días.\n\n"
                    f"Detalles:\n"
                    f"- Número de Orden: {encomienda.nroOrden or 'Sin número'}\n"
                    f"- Comitente: {comitente_nombre or 'No especificado'}\n"
                    f"- Expediente: {visacion_item.nro_expediente or 'N/A'}\n"
                    f"- Estado Actual: {visacion_item.controlestados.nombre if visacion_item.controlestados else 'N/A'}\n"
                    f"- Fecha de Caducidad: {visacion_item.fechacaducidad.strftime(FORMATO_FECHA_DIA_MES_ANO)}\n"
                    f"- Días Restantes: {dias_restantes}"
                )
                
                url_accion = f"/visaciones/encomienda/{visacion_item.id}/"
                
                # Metadatos adicionales
                metadatos = {
                    'dias_restantes': dias_restantes,
                    'fecha_caducidad': visacion_item.fechacaducidad.isoformat(),
                    'plantilla_visacion_id': plantilla_visacion.id,
                    'plantilla_visacion_nombre': plantilla_visacion.nombre,
                    'encomienda_id': encomienda.id,
                    'encomienda_numero': encomienda.nroOrden,
                    'nro_expediente': visacion_item.nro_expediente,
                    'plantilla_correo_id': plantilla_visacion.caducidad_plantilla_id.id if plantilla_visacion.caducidad_plantilla_id else None
                }
                
                # Enviar notificación a cada usuario con permisos
                for usuario in usuarios_con_permiso:
                    notificacion = ServicioNotificaciones.crear_notificacion(
                        usuario_destinatario=usuario,
                        tipo=TipoNotificacion.CADUCIDAD_VISACION,
                        titulo=titulo,
                        mensaje=mensaje,
                        visacion_encomienda=visacion_item,
                        estado_plantilla=plantilla_visacion,
                        url_accion=url_accion,
                        metadatos=metadatos
                    )
                    
                    if notificacion:
                        notificaciones_enviadas += 1
                        logger.info(f"Notificación de caducidad enviada a {usuario.username} para visación {visacion_item.id}")
            
            logger.info(f"Proceso de notificaciones de caducidad completado. {notificaciones_enviadas} notificaciones enviadas.")
            return notificaciones_enviadas
            
        except Exception as e:
            logger.error(f"Error en notificar_caducidad_visaciones: {str(e)}")
            return 0
    
    @staticmethod
    def _enviar_notificacion_entidad_estandar(visacion_encomienda, estado_anterior, estado_nuevo, entidad_destinataria):
        """
        Envía notificación estándar a la entidad sin template personalizado
        """
        from django.core.mail import send_mail
        
        try:
            # Preparar datos del mensaje
            encomienda = visacion_encomienda.encomiendaprofesional
            comitente_nombre = ""
            if encomienda.comitente:
                comitente_nombre = f"{encomienda.comitente.apellido} {encomienda.comitente.nombre}"
            
            # Crear mensaje
            asunto = f"[Agrimensura] Cambio de Estado de Visación - {estado_nuevo.nombre}"
            mensaje = f"""
Estimado/a {entidad_destinataria.nombre},

Le informamos que la visación de la encomienda ha cambiado de estado:

• Estado anterior: {estado_anterior.nombre if estado_anterior else 'N/A'}
• Estado actual: {estado_nuevo.nombre}
• Número de Orden: {encomienda.nroOrden or 'Sin número'}
• Comitente: {comitente_nombre or 'No especificado'}
• Expediente: {visacion_encomienda.nro_expediente or 'N/A'}
• Fecha: {datetime.now().strftime(FORMATO_FECHA_DIA_MES_ANO)}

Atentamente,
Sistema de Agrimensura
            """.strip()
            
            # Enviar email
            send_mail(
                subject=asunto,
                message=mensaje,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[entidad_destinataria.email],
                fail_silently=False,
            )
            
            logger.info(f"Notificación estándar de cambio de estado enviada a {entidad_destinataria.email}")
            return True
            
        except Exception as e:
            logger.error(f"Error enviando notificación estándar de cambio de estado: {str(e)}")
            return False
    
    @staticmethod
    def _enviar_notificacion_entidad_con_template(visacion_encomienda, estado_anterior, estado_nuevo, entidad_destinataria, plantilla_visacion):
        """
        Envía notificación a la entidad usando la plantilla de correo personalizada
        """
        from Mails.models import Plantillas
        from Mails.functions import RellenarPlantilla
        from django.core.mail import send_mail
        
        try:
            # Obtener la plantilla de correo
            plantilla_correo = plantilla_visacion.plantilla
            
            # Preparar datos para la plantilla
            encomienda = visacion_encomienda.encomiendaprofesional
            comitente_nombre = ""
            if encomienda.comitente:
                comitente_nombre = f"{encomienda.comitente.apellido} {encomienda.comitente.nombre}"
            
            fecha_hoy = datetime.now().date()
            
            dict_plantilla = {
                'nombre': entidad_destinataria.nombre,
                'entidad': entidad_destinataria.nombre,
                'estado_anterior': estado_anterior.nombre if estado_anterior else 'N/A',
                'estado_nuevo': estado_nuevo.nombre,
                'plantilla_visacion': plantilla_visacion.nombre,
                'nro_orden': encomienda.nroOrden or 'Sin número',
                'comitente_nombre': comitente_nombre or 'No especificado',
                'nro_expediente': visacion_encomienda.nro_expediente or 'N/A',
                'fecha_hoy': fecha_hoy.strftime(FORMATO_FECHA_DIA_MES_ANO),
                'estado_actual': estado_nuevo.nombre,
            }
            
            # Agregar fechas de la visación si están disponibles
            if visacion_encomienda.fechaestimacion:
                dict_plantilla['fecha_estimacion'] = visacion_encomienda.fechaestimacion.strftime(FORMATO_FECHA_DIA_MES_ANO)
            if visacion_encomienda.fechacaducidad:
                dict_plantilla['fecha_caducidad'] = visacion_encomienda.fechacaducidad.strftime(FORMATO_FECHA_DIA_MES_ANO)
            
            # Renderizar la plantilla HTML
            contenido_html = RellenarPlantilla(plantilla_correo, dict_plantilla)
            
            # Obtener el asunto de la plantilla o usar uno por defecto
            asunto = plantilla_correo.asunto if hasattr(plantilla_correo, 'asunto') and plantilla_correo.asunto else f"[Agrimensura] Cambio de Estado de Visación - {estado_nuevo.nombre}"
            
            # Enviar email con la plantilla personalizada
            send_mail(
                subject=asunto,
                message=f"Cambio de estado de visación de {estado_anterior.nombre if estado_anterior else 'N/A'} a {estado_nuevo.nombre}",  # Texto plano como fallback
                html_message=contenido_html,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[entidad_destinataria.email],
                fail_silently=False,
            )
            
            logger.info(f"Notificación con plantilla personalizada de cambio de estado enviada a {entidad_destinataria.email}")
            return True
            
        except Exception as e:
            logger.error(f"Error enviando notificación con plantilla personalizada: {str(e)}. Intentando con notificación estándar.")
            # Fallback a notificación estándar
            return ServicioNotificaciones._enviar_notificacion_entidad_estandar(
                visacion_encomienda, estado_anterior, estado_nuevo, entidad_destinataria
            )
    
    @staticmethod
    def _obtener_usuarios_con_permiso_notificaciones():
        """
        Obtiene los usuarios activos con permiso visaciones_notification
        """
        from django.contrib.auth.models import User
        from django.db import connection
        
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT DISTINCT u.id
                    FROM auth_user u
                    INNER JOIN users_perfil up ON u.id = up.user_id
                    INNER JOIN users_perfil_permisos upp ON up.id = upp.perfil_id
                    INNER JOIN users_permisos uper ON upp.permisos_id = uper.id
                    WHERE u.is_active = true
                    AND uper.nombre = 'visaciones_notificacion'
                """)
                user_ids = [row[0] for row in cursor.fetchall()]
            
            # Obtener objetos User
            usuarios = User.objects.filter(id__in=user_ids)
            return list(usuarios)
            
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error obteniendo usuarios con permiso: {str(e)}")
            return []


# Función para usar en cron jobs
def notificar_caducidad_visaciones_cron():
    """
    Función wrapper para usar en cron jobs
    """
    return ServicioNotificaciones.notificar_caducidad_visaciones()