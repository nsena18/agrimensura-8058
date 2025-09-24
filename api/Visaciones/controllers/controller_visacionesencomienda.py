from datetime import datetime, timedelta

from django.core.exceptions import FieldDoesNotExist, ObjectDoesNotExist
from django.db import transaction
from django.db.models import F, Value
from django.db.models.functions import Concat
from Expedientes.models import EncomiendaProfesional
from Mails.models import Casillas, ConfiguracionMail, Plantillas
from Mails.send import SendMail
from paradigma.objects.classes import DataTransferResultSet

from ..models import (AgrupacionVisaciones,
                      AgrupacionVisacionesVisacionesEncomiendas,
                      VisacionEncomienda, VisacionesEstadosPlantillas)
from ..serializers import VisacionEncomiendaSerializer
from ..services.services_visacionesencomiendas import Exists


def List(dto_drml, user=None):
    db_query = VisacionEncomienda.objects
    db_query = db_query.annotate(
        encomiendaprofesional_comitente_nombre = Concat(F('encomiendaprofesional__comitente__apellido'), Value(' '), F('encomiendaprofesional__comitente__nombre')),
        estadosplantillas_nombre =  F('estadosplantillas__nombre'),
        encomiendaprofesional_nroOrden = F('encomiendaprofesional__nroOrden'),
    )
    int_total_rows = db_query.count()
    
    # Manejo de errores en el filtrado para casos donde fechacaducidad o fechaestimacion son nulos
    try:
        db_query = dto_drml.FilterList(db_query)
    except Exception as e:
        print(f"Error en filtrado: {str(e)}")
        # Si hay error, continuamos sin aplicar el filtro problemático
    
    try:
        db_query = dto_drml.SortList(db_query)
    except Exception as e:
        print(f"Error en ordenamiento: {str(e)}")
        # Si hay error, continuamos sin aplicar el ordenamiento problemático
        
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)

    serialized = VisacionEncomiendaSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = VisacionEncomienda.objects.get(id=id)
        print(obj)
        serializer = VisacionEncomiendaSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)

def Create(data):
    if data.get('idGrupoVisacion'):
        print('here')
        return CreateByGroup(data)
    else:
        # SIEMPRE establecer estado "Creado" para nuevas visaciones
        # Ignorar cualquier estado_id que venga del frontend
        try:
            from ..models import ControlEstado
            estado_creado, _ = ControlEstado.objects.get_or_create(
                numero=0,
                defaults={
                    'nombre': 'Creado',
                    'es_ultimo': False,
                    'color_texto': 'f3eeee',
                    'color_fondo': 'f80a0a'
                }
            )
            # Forzar el estado "Creado" independientemente de lo que venga del frontend
            data['controlestados'] = estado_creado
            # Limpiar cualquier estado_id que venga del frontend o plantilla
            if 'estado_id' in data:
                del data['estado_id']
            if 'estado_id_write' in data:
                del data['estado_id_write']
        except Exception as e:
            print(f"Error creando estado Creado: {e}")
                
        obj = VisacionEncomienda(**data)
        obj.full_clean()
        obj.save()

    #obj.proximosEstado = proximosEstado
    #obj.save()

    return Get(obj.id)

def Edit(id, data):
    print(data)
    if Exists(id):
        obj = VisacionEncomienda.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        #obj.proximosEstado.set(proximosEstado)
        #obj.save()

        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        VisacionEncomienda.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)

def GetVisacionesEncomiendas(idEncomienda, fields = None, depth = None):
    if EncomiendaProfesional.objects.filter(id=idEncomienda).exists():
        observaciones = VisacionEncomienda.objects.filter(encomiendaprofesional_id=idEncomienda)
        serializer = VisacionEncomiendaSerializer(
            observaciones,
            many=True,
            fields=fields or None,
            depth=depth or None
        )
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
def CreateByGroup(data):
    """
    Crear multiples visaciones
    """
    grupo_id = data.get('idGrupoVisacion')
    print(grupo_id)
    try:
        grupo = AgrupacionVisaciones.objects.get(id=int(grupo_id))
    except AgrupacionVisaciones.DoesNotExist:
        raise ValueError(f"Grupo de visaciones {grupo_id} no encontrado")

    # Obtener las visaciones del grupo a través de la relación many-to-many
    visaciones_grupo = AgrupacionVisacionesVisacionesEncomiendas.objects.filter(
        agrupacion_visaciones_id=grupo_id
    ).select_related('visaciones_encomiendas')

    print('visaciones:', visaciones_grupo)
    if not visaciones_grupo.exists():
        raise ValueError("El grupo no tiene visaciones configuradas")

    visaciones_creadas = []

    # SIEMPRE establecer estado "Creado" para nuevas visaciones (grupo)
    # Ignorar cualquier estado_id que venga del frontend
    try:
        from ..models import ControlEstado
        estado_creado, _ = ControlEstado.objects.get_or_create(
            numero=0,
            defaults={
                'nombre': 'Creado',
                'es_ultimo': False,
                'color_texto': 'f3eeee',
                'color_fondo': 'f80a0a'
            }
        )
        # Forzar el estado "Creado" independientemente de lo que venga del frontend
        data['controlestados'] = estado_creado
        # Limpiar cualquier estado_id que venga del frontend o plantilla
        if 'estado_id' in data:
            del data['estado_id']
        if 'estado_id_write' in data:
            del data['estado_id_write']
    except Exception as e:
        print(f"Error creando estado Creado en grupo: {e}")

    with transaction.atomic():
        for i, relacion in enumerate(visaciones_grupo):
            visacion_plantilla = relacion.visaciones_encomiendas
            datos_visacion = data.copy()
            datos_visacion['estadosplantillas'] = visacion_plantilla

            # Remover el campo que no existe en el modelo
            if 'idGrupoVisacion' in datos_visacion:
                del datos_visacion['idGrupoVisacion']
            if 'idGruposVisaciones' in datos_visacion:
                del datos_visacion['idGruposVisaciones']

            # Calcular fechas progresivas solo para visaciones después de la primera
            if i > 0 and visacion_plantilla.diasestimados:
                dias_adicionales = visacion_plantilla.diasestimados * i

                if 'fechaestimacion' in datos_visacion:
                    fecha_base = datos_visacion['fechaestimacion']
                    if isinstance(fecha_base, str):
                        fecha_base = datetime.strptime(fecha_base, '%Y-%m-%d').date()
                    datos_visacion['fechaestimacion'] = fecha_base + timedelta(days=dias_adicionales)

                if 'fechacaducidad' in datos_visacion:
                    fecha_base = datos_visacion['fechacaducidad']
                    if isinstance(fecha_base, str):
                        fecha_base = datetime.strptime(fecha_base, '%Y-%m-%d').date()
                    datos_visacion['fechacaducidad'] = fecha_base + timedelta(days=dias_adicionales)

            # Limpiar campos que pueden causar conflictos
            if 'estado_id' in datos_visacion:
                del datos_visacion['estado_id']
            if 'estado_id_write' in datos_visacion:
                del datos_visacion['estado_id_write']
            
            # Asegurar que el estado "Creado" esté en cada visación individual
            datos_visacion['controlestados'] = data['controlestados']

            print(f"Creando visación {i+1} con datos:", datos_visacion.keys())

            # Crear la visación
            obj = VisacionEncomienda(**datos_visacion)
            obj.full_clean()
            obj.save()

            visaciones_creadas.append(obj)

    if visaciones_creadas:
        # Retornar solo la primera visación para mantener consistencia con Create()
        return Get(visaciones_creadas[0].id)
    else:
        raise ValueError("No se pudieron crear las visaciones")

def sendEmailVisacionEstimadoVencida():
    """
    Enviar correo de visación estimada vencida
    debe enviar el correo a una entidad de tipo
    EncomiendaProfesional, que es la que tiene el campo email
    """
    print("Iniciando proceso de envío de correos de visaciones vencidas")
    try:
        config = ConfiguracionMail.objects.get(id=1)
        print(f"Configuración de mail ID: {config.id}, Casilla ID: {config.casilla_id}")
        fecha_hoy = datetime.now().date()

        # Obtener casilla de correo una sola vez
        try:
            casilla = Casillas.objects.get(id=config.casilla_id)
            print(f"Casilla encontrada - Nombre: {casilla.nombre}, Host: {casilla.host}, Port: {casilla.port}, Username: {casilla.username}")
        except Casillas.DoesNotExist:
            print(f"Error: No se encontró la casilla de correo configurada con ID: {config.casilla_id}")
            return

        # Filtrar visaciones donde la fecha de hoy sea mayor a la fecha de estimación
        # y que estén en estados 5 o 6 (estados que requieren notificación)
        visaciones_vencidas = VisacionEncomienda.objects.filter(
            fechaestimacion__lt=fecha_hoy,
            controlestados_id__in=[5, 6]  # Solo estados 5 y 6
        ).select_related(
            'estadosplantillas',
            'estadosplantillas__vencimiento_plantilla_id',  # Cargar la plantilla de correo
            'encomiendaprofesional__comitente',
            'controlestados'
        )

        print(f"Se encontraron {visaciones_vencidas.count()} visaciones vencidas en estados 5 y 6")

        # Importar librerías necesarias para envío directo
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        from Mails.functions import RellenarPlantilla

        for visacion_item in visaciones_vencidas:
            plantilla_visacion = visacion_item.estadosplantillas

            print(f"Procesando visación ID: {visacion_item.id}, Estado ID: {visacion_item.controlestados_id}, Estado: {visacion_item.controlestados.nombre if visacion_item.controlestados else 'N/A'}")

            # Verificar si está activa la notificación de vencimiento para entidades
            if not plantilla_visacion.vencimiento_notificacion_entidad_active:
                print(f"Visación {visacion_item.id} omitida - notificación no activa")
                continue

            # Verificar si tiene plantilla de vencimiento configurada
            if not plantilla_visacion.vencimiento_plantilla_id:
                print(f"Visación {visacion_item.id} omitida - sin plantilla de vencimiento")
                continue

            # Obtener la plantilla de correo desde Mails.Plantillas
            plantilla_correo = plantilla_visacion.vencimiento_plantilla_id
            print(f"Plantilla de correo encontrada - ID: {plantilla_correo.id}")

            # Obtener la entidad destinataria desde la plantilla de visación
            entidad_destinataria = plantilla_visacion.comitentesentidades
            if not entidad_destinataria or not entidad_destinataria.email:
                # Si no hay entidad en la plantilla, usar el email del comitente
                comitente = visacion_item.encomiendaprofesional.comitente
                if not comitente or not comitente.email:
                    print(f"Visación {visacion_item.id} omitida - sin email destinatario")
                    continue
                email_destinatario = comitente.email
                nombre_destinatario = f"{comitente.apellido} {comitente.nombre}"
            else:
                email_destinatario = entidad_destinataria.email
                nombre_destinatario = entidad_destinataria.nombre

            # Calcular días de retraso
            dias_retraso = (fecha_hoy - visacion_item.fechaestimacion).days

            # Preparar datos para la plantilla de correo
            dict_plantilla = {
                'nombre_destinatario': nombre_destinatario,
                'nro_orden': visacion_item.encomiendaprofesional.nroOrden,
                'nombre_visacion': plantilla_visacion.nombre,
                'fecha_estimacion': visacion_item.fechaestimacion.strftime('%d/%m/%Y'),
                'fecha_hoy': fecha_hoy.strftime('%d/%m/%Y'),
                'dias_retraso': dias_retraso,
                'nro_expediente': visacion_item.nro_expediente,
                'estado_actual': visacion_item.controlestados.nombre,
                'comitente_nombre': f"{visacion_item.encomiendaprofesional.comitente.apellido} {visacion_item.encomiendaprofesional.comitente.nombre}" if visacion_item.encomiendaprofesional.comitente else 'No especificado'
            }

            print(f"Enviando correo a: {email_destinatario}")
            print(f"Datos para plantilla: {dict_plantilla}")

            try:
                # Renderizar la plantilla HTML con los datos
                contenido_html = RellenarPlantilla(plantilla_correo, dict_plantilla)
                print(f"Plantilla renderizada exitosamente. Longitud: {len(contenido_html)} caracteres")

                # Obtener el asunto de la plantilla o usar uno por defecto
                asunto = plantilla_correo.asunto if hasattr(plantilla_correo, 'asunto') and plantilla_correo.asunto else f"Visación Vencida - {plantilla_visacion.nombre} - Orden: {visacion_item.encomiendaprofesional.nroOrden}"

                # Crear mensaje de correo con HTML
                msg = MIMEMultipart('alternative')
                msg['Subject'] = asunto
                msg['From'] = casilla.username
                msg['To'] = email_destinatario

                # Crear versión HTML del mensaje
                parte_html = MIMEText(contenido_html, 'html', 'utf-8')
                msg.attach(parte_html)

                # Enviar usando la misma lógica que testEmailConTLS
                correo_enviado = False

                # Intentar envío con TLS primero
                try:
                    print("Intentando envío con TLS...")
                    server = smtplib.SMTP(casilla.host, casilla.port)
                    server.starttls()
                    server.login(casilla.username, casilla.password)
                    server.send_message(msg)
                    server.quit()
                    print(f"✅ Correo de vencimiento enviado exitosamente con TLS a {email_destinatario} para visación {plantilla_visacion.nombre} - Retraso: {dias_retraso} días")
                    correo_enviado = True
                except Exception as e:
                    print(f"❌ Error con TLS: {str(e)}")

                # Si TLS falla, intentar sin TLS
                if not correo_enviado:
                    try:
                        print("Intentando envío sin TLS...")
                        server = smtplib.SMTP(casilla.host, casilla.port)
                        server.login(casilla.username, casilla.password)
                        server.send_message(msg)
                        server.quit()
                        print(f"✅ Correo de vencimiento enviado exitosamente sin TLS a {email_destinatario} para visación {plantilla_visacion.nombre} - Retraso: {dias_retraso} días")
                        correo_enviado = True
                    except Exception as e:
                        print(f"❌ Error sin TLS: {str(e)}")

                if not correo_enviado:
                    print(f"❌ No se pudo enviar correo para visación ID: {visacion_item.id}")

            except Exception as e:
                print(f"❌ Error al procesar plantilla o enviar correo para visación ID {visacion_item.id}: {str(e)}")
                import traceback
                print(f"Traceback completo: {traceback.format_exc()}")

        print("Proceso de envío de correos de visaciones vencidas completado")

    except Exception as e:
        print(f"Error general en sendEmailVisacionEstimadoVencida: {str(e)}")
        import traceback
        print(f"Traceback completo: {traceback.format_exc()}")


def SendEmailVisacionPorCaducar():
    """
    Enviar correo de visación por caducar a staff con permiso visaciones_notification
    """
    print("Iniciando proceso de envío de correos de visaciones por caducar")
    try:
        config = ConfiguracionMail.objects.get(id=1)
        print(f"Configuración de mail ID: {config.id}, Casilla ID: {config.casilla_id}")

        # Obtener casilla de correo una sola vez
        try:
            casilla = Casillas.objects.get(id=config.casilla_id)
            print(f"Casilla encontrada - Nombre: {casilla.nombre}, Host: {casilla.host}, Port: {casilla.port}, Username: {casilla.username}")
        except Casillas.DoesNotExist:
            print(f"Error: No se encontró la casilla de correo configurada con ID: {config.casilla_id}")
            return

        # Obtener usuarios del staff con permiso visaciones_notification
        from django.contrib.auth.models import User
        from django.db import connection

        try:
            # Consulta SQL que une las tres tablas: user_perfil -> user_perfil_permisos -> user_permiso
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT DISTINCT u.email, u.first_name, u.last_name
                    FROM auth_user u
                    INNER JOIN users_perfil up ON u.id = up.user_id
                    INNER JOIN users_perfil_permisos upp ON up.id = upp.perfil_id
                    INNER JOIN users_permisos uper ON upp.permisos_id = uper.id
                    WHERE u.is_staff = true
                    AND u.is_active = true
                    AND uper.nombre = 'visaciones_notification'
                    AND u.email IS NOT NULL
                    AND u.email != ''
                """)
                staff_with_permission = cursor.fetchall()

            # Convertir a lista
            staff_with_email = [(email, first_name, last_name) for email, first_name, last_name in staff_with_permission if email]

            print(f"Usuarios del staff con permiso visaciones_notification: {len(staff_with_email)}")
            for email, first_name, last_name in staff_with_email:
                print(f"  - {email} ({first_name} {last_name})")

            if not staff_with_email:
                print("No se encontraron usuarios del staff con permiso visaciones_notification y email válido")
                return

        except Exception as e:
            print(f"Error al buscar usuarios con permiso: {str(e)}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
            return

        # Obtener visaciones que están próximas a caducar
        fecha_hoy = datetime.now().date()

        visaciones_por_caducar = VisacionEncomienda.objects.filter(
            fechacaducidad__gt=fecha_hoy
        ).select_related(
            'estadosplantillas',
            'estadosplantillas__caducidad_plantilla_id',  # Cargar la plantilla de correo
            'encomiendaprofesional__comitente',
            'controlestados'
        )

        print(f"Se encontraron {visaciones_por_caducar.count()} visaciones próximas a caducar")

        # Importar librerías necesarias para envío directo
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        from Mails.functions import RellenarPlantilla

        for visacion_item in visaciones_por_caducar:
            plantilla_visacion = visacion_item.estadosplantillas

            print(f"Procesando visación ID: {visacion_item.id}, Estado: {visacion_item.controlestados.nombre if visacion_item.controlestados else 'N/A'}")

            # Verificar si está activa la notificación interna de caducidad
            if not plantilla_visacion.caducidad_notificacion_interno_active:
                print(f"Visación {visacion_item.id} omitida - notificación no activa")
                continue

            # Verificar si tiene plantilla de caducidad configurada
            if not plantilla_visacion.caducidad_plantilla_id:
                print(f"Visación {visacion_item.id} omitida - sin plantilla de caducidad")
                continue

            # Obtener la plantilla de correo desde Mails.Plantillas
            plantilla_correo = plantilla_visacion.caducidad_plantilla_id
            print(f"Plantilla de correo encontrada - ID: {plantilla_correo.id}")

            # Calcular días restantes hasta caducidad
            dias_restantes = (visacion_item.fechacaducidad - fecha_hoy).days
            dias_previos_configurados = plantilla_visacion.caducidad_dias_previos or 0

            # Solo enviar si coincide con los días previos configurados
            if dias_restantes != dias_previos_configurados:
                print(f"Visación {visacion_item.id} omitida - días restantes ({dias_restantes}) no coinciden con configuración ({dias_previos_configurados})")
                continue

            print(f"Enviando notificación de caducidad para visación {visacion_item.id} - {dias_restantes} días restantes")

            # Preparar datos para la plantilla de correo según el formato especificado
            dict_plantilla = {
                'plantilla_visacion': plantilla_visacion.nombre,
                'nro_orden': visacion_item.encomiendaprofesional.nroOrden,
                'fecha_estimacion': visacion_item.fechaestimacion.strftime('%d/%m/%Y'),
                'fecha_caducidad': visacion_item.fechacaducidad.strftime('%d/%m/%Y'),
                'fecha_hoy': fecha_hoy.strftime('%d/%m/%Y'),
                'dias_restantes': dias_restantes,
                'dias_retraso': (fecha_hoy - visacion_item.fechaestimacion).days if visacion_item.fechaestimacion < fecha_hoy else 0,
                'nro_expediente': visacion_item.nro_expediente,
                'estado_actual': visacion_item.controlestados.nombre if visacion_item.controlestados else 'N/A',
                'comitente_nombre': f"{visacion_item.encomiendaprofesional.comitente.apellido} {visacion_item.encomiendaprofesional.comitente.nombre}" if visacion_item.encomiendaprofesional.comitente else 'No especificado'
            }

            print(f"Datos para plantilla: {dict_plantilla}")

            # Renderizar la plantilla HTML con los datos
            try:
                contenido_html = RellenarPlantilla(plantilla_correo, dict_plantilla)
                print(f"Plantilla renderizada exitosamente. Longitud: {len(contenido_html)} caracteres")

                # Obtener el asunto de la plantilla o usar uno por defecto
                asunto = plantilla_correo.asunto if hasattr(plantilla_correo, 'asunto') and plantilla_correo.asunto else f"Notificación: Visación próxima a caducar - {plantilla_visacion.nombre} - Orden: {visacion_item.encomiendaprofesional.nroOrden}"

            except Exception as e:
                print(f"❌ Error al renderizar plantilla para visación ID {visacion_item.id}: {str(e)}")
                continue

            # Enviar correo a cada miembro del staff
            for email_staff, first_name, last_name in staff_with_email:
                nombre_destinatario = f"{first_name} {last_name}".strip() or email_staff

                # Agregar el nombre del destinatario a los datos de la plantilla
                dict_plantilla_personalizada = dict_plantilla.copy()
                dict_plantilla_personalizada['nombre'] = nombre_destinatario

                # Renderizar la plantilla personalizada
                try:
                    contenido_html_personalizado = RellenarPlantilla(plantilla_correo, dict_plantilla_personalizada)
                except Exception as e:
                    print(f"❌ Error al renderizar plantilla personalizada para {email_staff}: {str(e)}")
                    contenido_html_personalizado = contenido_html  # Usar contenido sin personalizar

                print(f"Enviando correo a staff: {email_staff} ({nombre_destinatario})")

                try:
                    # Crear mensaje de correo con HTML
                    msg = MIMEMultipart('alternative')
                    msg['Subject'] = asunto
                    msg['From'] = casilla.username
                    msg['To'] = email_staff

                    # Crear versión HTML del mensaje
                    parte_html = MIMEText(contenido_html_personalizado, 'html', 'utf-8')
                    msg.attach(parte_html)

                    # Intentar envío con TLS primero
                    correo_enviado = False
                    try:
                        print(f"  Intentando envío con TLS a {email_staff}...")
                        server = smtplib.SMTP(casilla.host, casilla.port)
                        server.starttls()
                        server.login(casilla.username, casilla.password)
                        server.send_message(msg)
                        server.quit()
                        print(f"  ✅ Correo enviado exitosamente con TLS a {email_staff}")
                        correo_enviado = True
                    except Exception as e:
                        print(f"  ❌ Error con TLS: {str(e)}")

                    # Si TLS falla, intentar sin TLS
                    if not correo_enviado:
                        try:
                            print(f"  Intentando envío sin TLS a {email_staff}...")
                            server = smtplib.SMTP(casilla.host, casilla.port)
                            server.login(casilla.username, casilla.password)
                            server.send_message(msg)
                            server.quit()
                            print(f"  ✅ Correo enviado exitosamente sin TLS a {email_staff}")
                            correo_enviado = True
                        except Exception as e:
                            print(f"  ❌ Error sin TLS: {str(e)}")

                    if not correo_enviado:
                        print(f"  ❌ No se pudo enviar correo a {email_staff}")

                except Exception as e:
                    print(f"❌ Error al crear mensaje para {email_staff}: {str(e)}")
                    import traceback
                    print(f"Traceback: {traceback.format_exc()}")

        print("Proceso de envío de correos de visaciones por caducar completado")

    except Exception as e:
        print(f"Error general en SendEmailVisacionPorCaducar: {str(e)}")
        import traceback
        print(f"Traceback completo: {traceback.format_exc()}")
