from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_encomiendaprofesional import Exists
from ..serializers import EncomiendaProfesionalSerializer, CambioEstadoEncomiendaProfesionalSerializer, EncomiendaProfesionalLiteSerializer, EncomiendaProfesionalEstadoDeudaSerializer
from ..models import EncomiendaProfesional, CambioEstadoEncomiendaProfesional, DocumentosEncomiendas, DiasEstimadosEncomienda, EstadosEncomienda

from django.db.models import F, Value, Q, Case, When, BooleanField, IntegerField, CharField, DateTimeField, OuterRef, Subquery, Sum, FloatField, ExpressionWrapper
from django.db.models.functions import Concat, Coalesce

from Mails.models import Casillas, Plantillas, ConfiguracionMail
from Mails.send import SendMail
from CuentasCorrientes.models import CuentasCorrientes, AplicacionesEncomienda

from django.conf import settings

from rest_framework.serializers import ValidationError, ErrorDetail

from django.db import transaction

import os
from datetime import datetime, timedelta, date

from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY

from reportlab.lib import colors
from reportlab.platypus import Table
from reportlab.platypus import SimpleDocTemplate, Paragraph, TableStyle
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet

from reportlab.pdfbase.pdfmetrics import stringWidth

from django.http import HttpResponse, JsonResponse

from renderPDF.render_pdf import render_table_to_pdf_ew, render_to_pdf

from CuentasCorrientes.controllers.controller_cuentascorrientes import EstadoDeuda as CreateEstadoDeuda

def List(dto_drml, user):
    db_query = EncomiendaProfesional.objects

    sq_cambioEstado = CambioEstadoEncomiendaProfesional.objects.filter(encomienda_id=OuterRef('pk'), estado=OuterRef('estado')).order_by('-fecha')
    sq_diasEstimados = DiasEstimadosEncomienda.objects.filter(encomienda_id=OuterRef('pk'), estado=OuterRef('estado'), habilitado=True).values('diasEstimados')[:1]

    db_query = db_query.annotate(
        diasEst = Coalesce(Subquery(sq_diasEstimados, output_field=IntegerField()), -1),
        cambioEst = Coalesce(Subquery(sq_cambioEstado.values('fecha')[:1], output_field=DateTimeField()), None),
        # cambioEst = Value(datetime.today(), output_field=DateTimeField()),
        comitente_nombre = Concat(F('comitente__apellido'), Value(' '), F('comitente__nombre')),
        comitente_telefonos = Concat(F('comitente__telefono'), Value(', '), F('comitente__telefono2'), Value(', '), F('comitente__telefono3')),
        domicilio = Concat(F('calle'), Value(' '), F('numero')),
        tipoEncomienda__nombre = F('tipoEncomienda__nombre'),
        objeto__nombre = F('objeto__nombre'),
    )

    db_query = db_query.annotate(
        alarma = Case(
            # Funciona en sqlite
            # When(Q(estado__lte=1) & ~Q(diasEst=-1) & Q(fechaIngreso__date__lte=(datetime.today() - timedelta(days=(0)))), then=True),
            # When(Q(estado__gt=1) & ~Q(diasEst=-1) & Q(cambioEst__date__lte=(datetime.today() - (timedelta(days=0)))), then=True),
            # Funciona en Posgress
            When(Q(estado__lte=1) & ~Q(diasEst=-1) & Q(fechaIngreso__date__lte=(datetime.today() - (timedelta(days=1) * F('diasEst')))), then=True),
            When(Q(estado__gt=1) & ~Q(diasEst=-1) & ~Q(cambioEst=None) & Q(cambioEst__date__lte=(datetime.today() - (timedelta(days=1) * F('diasEst')))), then=True),
            default=False,
            output_field=BooleanField()
        ),
    )
    
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = EncomiendaProfesionalSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = EncomiendaProfesional.objects.get(id=id)
        serializer = EncomiendaProfesionalSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data, archivoAdjunto=None, documentos_data=None, diasEstimadosEncomienda=None):
    with transaction.atomic():
        obj = EncomiendaProfesional(**data)
        if(EncomiendaProfesional.objects.filter(nroOrden=data['nroOrden']).count()>0):
            raise ValidationError({'nroOrden': [ErrorDetail('El Número de orden ya existe'),]})

        obj.full_clean()
        obj.save()
        # Se cargan los archivos
        if documentos_data != None:
            ar_documentos_id = [documento_data['id'] for documento_data in documentos_data if 'id' in documento_data] #ids que me manda el front end

            for documento_data in documentos_data:
                new_documento = DocumentosEncomiendas(**documento_data)
                new_documento.encomienda = obj
                new_documento.save()
        
        if (archivoAdjunto!=None):
            obj.archivoAdjunto = archivoAdjunto
            obj.save()

        # Se cargan los dias Estimados por cada estado
        if ((diasEstimadosEncomienda!=None) and (len(diasEstimadosEncomienda)>0)):
            AsignarDiasEstimados(obj.id, diasEstimadosEncomienda)

        return Get(obj.id)

def Edit(id, data, archivoAdjunto, documentos_data):
    if Exists(id):
        with transaction.atomic():
            obj = EncomiendaProfesional.objects.get(id=id)

            if documentos_data != None:
                ar_documentos_id = [documento_data['id'] for documento_data in documentos_data if 'id' in documento_data] #ids que me manda el front end
                ar_ids_borrar_archivos = DocumentosEncomiendas.objects.filter(encomienda_id=id).filter(~Q(id__in=ar_documentos_id)) #Guardo los ids que tengo que borrar para eliminar los archivos fisicamente
                ar_valid_ids = DocumentosEncomiendas.objects.filter(encomienda_id=id).values_list('id', flat=True) #ids que tengo que conservar
                for archivo in ar_ids_borrar_archivos:
                    try:
                        tempdir = os.path.join(settings.BASE_DIR, archivo.archivo.path)
                        if os.path.isfile(tempdir):#existe el archivo fisicamente
                            os.remove(tempdir) #borro el archivo fisicamente
                            archivo.delete()   #borro de la bd el link
                        else:
                            archivo.delete()   #borro de la bd el link xq ya no existe fisicamente
                    except:
                        print("No se pudo eliminar el archivo " + str(archivo.archivo.path))

                for documento_data in documentos_data:
                    if 'id' in documento_data and documento_data['id'] != None and documento_data['id'] in ar_valid_ids: #edito uno que ya esta {no hago nada}
                        print('?')
                    elif 'id' in documento_data:
                        print('?')
                    else:
                        new_documento = DocumentosEncomiendas(**documento_data)
                        new_documento.encomienda = obj
                        new_documento.save()

            for field, value in data.items():
                setattr(obj, field, value)

            if (archivoAdjunto!=None):
                obj.archivoAdjunto = archivoAdjunto

            obj.full_clean()
            obj.save()
            return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

# Edita una encomienda desde panelcliente (solo modifica los archivos relacionados a la misma y envia mail SendMailEditCliente())
def EditCliente(id, documentos_data):
    if Exists(id):
        with transaction.atomic():
            obj = EncomiendaProfesional.objects.get(id=id)

            if documentos_data != None:
                ar_documentos_id = [documento_data['id'] for documento_data in documentos_data if 'id' in documento_data] #ids que me manda el front end
                ar_ids_borrar_archivos = DocumentosEncomiendas.objects.filter(encomienda_id=id).filter(~Q(id__in=ar_documentos_id)) #Guardo los ids que tengo que borrar para eliminar los archivos fisicamente
                ar_valid_ids = DocumentosEncomiendas.objects.filter(encomienda_id=id).values_list('id', flat=True) #ids que tengo que conservar
                
                for archivo in ar_ids_borrar_archivos:
                    try:
                        tempdir = os.path.join(settings.BASE_DIR, archivo.archivo.path)
                        if os.path.isfile(tempdir):#existe el archivo fisicamente
                            os.remove(tempdir) #borro el archivo fisicamente
                            archivo.delete()   #borro de la bd el link
                        else:
                            archivo.delete()   #borro de la bd el link xq ya no existe fisicamente
                    except:
                        print("No se pudo eliminar el archivo " + str(archivo.archivo.path))

                for documento_data in documentos_data:
                    if 'id' in documento_data and documento_data['id'] != None and documento_data['id'] in ar_valid_ids: #edito uno que ya esta {no hago nada}
                        print('?')
                    elif 'id' in documento_data:
                        print('?')
                    else:
                        new_documento = DocumentosEncomiendas(**documento_data)
                        new_documento.encomienda = obj
                        new_documento.save()

                # if(len(ar_valid_ids) != len(documentos_data)):
                SendMailEditCliente(obj.id, '')

            # obj.full_clean()
            # obj.save()
            return {'success': True}
    else:
        raise ObjectDoesNotExist(id)

# Elimina una encomienda y los archivos que pertenezcan a la misma
def Delete(id):
    if Exists(id):
        ar_documentos = DocumentosEncomiendas.objects.filter(encomienda_id=id).values('id')
        if ar_documentos.count() >= 0:
            for documento in ar_documentos:
                EliminarDocumentosEncomiendas(documento['id'])
        EncomiendaProfesional.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)

# Elimina un documento dependiendo el id (DocumentosEncomiendas)
def EliminarDocumentosEncomiendas(id):
    obj = DocumentosEncomiendas.objects.get(id=id)
    url_anter = obj.archivo
    str_dir = os.path.join(settings.BASE_DIR, url_anter.path)
    os.remove(str_dir)
    obj.delete()

# Crea un cambio de estado para una encomienda dada (id) y envia email (SendMailCambioEstado)
def CambioEstado(id, data, archivoAdjunto, archivoAdjunto2):
    if Exists(id):
        with transaction.atomic():
            obj = EncomiendaProfesional.objects.get(id=id)
            
            # Obtener etapa anterior para notificaciones
            etapa_anterior = None
            if data['estadoAnterior']:
                try:
                    etapa_anterior = EstadosEncomienda.objects.get(numero=data['estadoAnterior'])
                except EstadosEncomienda.DoesNotExist:
                    pass
            
            obj.estado = data['estado']
            if(('importePresupuesto' in data)):
                obj.importePresupuesto = data['importePresupuesto']
                data.pop('importePresupuesto', None)

            obj.save()

            objCambioEstado = CambioEstadoEncomiendaProfesional(**data)
            objCambioEstado.encomienda = obj

            objCambioEstado.save()

            if (archivoAdjunto!=None):
                objCambioEstado.archivoAdjunto = archivoAdjunto
                objCambioEstado.save()

            if (archivoAdjunto2!=None):
                objCambioEstado.archivoAdjunto2 = archivoAdjunto2
                objCambioEstado.save()
            
            # Enviar email tradicional
            SendMailCambioEstado(objCambioEstado.id, '',data['estadoAnterior'])
            
            # Enviar notificación al colaborador de la nueva etapa
            try:
                etapa_nueva = EstadosEncomienda.objects.get(numero=data['estado'])
                
                # Importar aquí para evitar dependencias circulares
                from Visaciones.services_notificaciones import ServicioNotificaciones
                
                ServicioNotificaciones.notificar_cambio_etapa_encomienda(
                    encomienda=obj,
                    etapa_anterior=etapa_anterior,
                    etapa_nueva=etapa_nueva
                )
                
                import logging
                logger = logging.getLogger(__name__)
                logger.info(f"Notificación enviada para cambio de etapa de encomienda {id}")
                
            except EstadosEncomienda.DoesNotExist:
                pass
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error enviando notificación para encomienda {id}: {str(e)}")
                # No fallar la transacción por error de notificación

            if((data['estadoAnterior']==2) and (data['estado']==3) and (obj.importePresupuesto>0)):
                CreateEstadoDeuda(id, {'comitente_id': obj.comitente_id,
                                        'detalle': 'Aceptacion de presupuesto',
                                        'importe': obj.importePresupuesto,
                                        'tipo': 1,
                                        'fecha': date.today().strftime("%Y-%m-%d")})
        
    else:
        raise ObjectDoesNotExist(id)

# Retrocede una encomienda al estado anterior si es posible
def RestrocederEstado(id):
    if ((Exists(id)) and (CambioEstadoEncomiendaProfesional.objects.filter(encomienda_id=id).count()>0)):
        with transaction.atomic():
            CambioEstadoEncomiendaProfesional.objects.filter(encomienda_id=id).order_by('-fecha').first().delete()
            estado=1
            if(CambioEstadoEncomiendaProfesional.objects.filter(encomienda_id=id).count()>0):
                estado = CambioEstadoEncomiendaProfesional.objects.filter(encomienda_id=id).order_by('-fecha').first().estado
            obj = EncomiendaProfesional.objects.get(id=id)
            obj.estado = estado
            obj.save()

    else:
        raise ObjectDoesNotExist(id)


# Asigna los dias estimados para cada estado de una encomienda, recorre los estados si existe la relacion de estado 
# encomienda le reemplaza los valores sino crea la relacion (array[estado: int, diasEstimados: int, habilitado: bool])
def AsignarDiasEstimados(id, data):
    for d in data:
        if(DiasEstimadosEncomienda.objects.filter(encomienda_id=id, estado=d['estado']).count()>0):
            DiasEstimadosEncomienda.objects.filter(encomienda_id=id, estado=d['estado']).update(diasEstimados=d['diasEstimados'], habilitado=d['habilitado'])
        else:
            newDias = DiasEstimadosEncomienda()
            newDias.id = None
            newDias.encomienda_id = id
            newDias.estado = d['estado']
            newDias.diasEstimados = d['diasEstimados']
            newDias.habilitado = d['habilitado']
            newDias.save()

# (ECE) Envia mail cuando se edita una encomienda desde panelcliente, se adjuntan todos los archivos de la encomienda (DocumentosEncomiendas)
def SendMailEditCliente(id, mensaje=''): #Mail al editar una encomienda del lado cliente
    obj = EncomiendaProfesional.objects.get(id=id)
    serializer = EncomiendaProfesionalSerializer(obj, fields=([]), depth=(None))
    objEncomienda = serializer.data
    config = ConfiguracionMail.objects.get(id=1)

    data = objEncomienda
    archivosEncomienda = []
    for de in data['documentos_encomiendas']:
        archivosEncomienda.append({'url': "http://" + settings.HOST_IP + "/expedientes/encomiendaprofesional/"+str(id)+"/documento/"+str(de['id']) + "/?hash="+de['hash'],
                                    'nombre': de['nombre']})
    data['linkArchivos'] = archivosEncomienda
    
    if ((config.emailRUA!="") and (config.casilla!=None) and (config.plantillaECE!=None) and (config.activeECE==True)):
        try:
            SendMail([config.emailRUA], config.casilla, config.plantillaECE, data, mensaje, '')
        except:
            print('-')
    if ((objEncomienda['comitente']['email'] != "") and (config.casilla!=None) and (config.plantillaECE!=None) and (config.activeECE==True)):
        
        casilla = config.casilla
        plantilla = config.plantillaECE
        SendMail([objEncomienda['comitente']['email']], casilla, plantilla, data, mensaje)
    else:
        return False

# (EPP) No se usa (se reemplazo por SendMailCambioEstado)
def SendMailPresupuesto(id, mensaje=''):
    objCE = CambioEstadoEncomiendaProfesional.objects.get(id=id)
    serializer = CambioEstadoEncomiendaProfesionalSerializer(objCE, fields=([]), depth=(None))
    objCambioEstado = serializer.data
    config = ConfiguracionMail.objects.get(id=1)
    if ((objCambioEstado['encomienda']['comitente']['email'] != "") and (config.casilla!=None) and (config.plantillaEPP!=None) and (config.activeEPP==True)):
        data = objCambioEstado
        data['linkArchivoAdjunto'] = "http://" + settings.HOST_IP + "/expedientes/encomiendaprofesional/cambioestado/archivoadjunto/" + str(id) + "/"
        casilla = config.casilla
        plantilla = config.plantillaEPP
        SendMail([objCambioEstado['encomienda']['comitente']['email']], casilla, plantilla, data, mensaje)
    else:
        return False

# (EPF) No se usa (se reemplazo por SendMailCambioEstado)
def SendMailFinalizado(id, mensaje=''):
    objCE = CambioEstadoEncomiendaProfesional.objects.get(id=id)
    serializer = CambioEstadoEncomiendaProfesionalSerializer(objCE, fields=([]), depth=(None))
    objCambioEstado = serializer.data
    config = ConfiguracionMail.objects.get(id=1)
    if ((objCambioEstado['encomienda']['comitente']['email'] != "") and (config.casilla!=None) and (config.plantillaEPF!=None) and (config.activeEPF==True)):
        data = objCambioEstado
        data['linkArchivoAdjunto'] = "http://" + settings.HOST_IP + "/expedientes/encomiendaprofesional/cambioestado/archivoadjunto/" + str(id) + "/"
        casilla = config.casilla
        plantilla = config.plantillaEPF
        SendMail([objCambioEstado['encomienda']['comitente']['email']], casilla, plantilla, data, mensaje)
    else:
        return False

# def SendMailCambioEstado(id, mensaje=''):
#     objCE = CambioEstadoEncomiendaProfesional.objects.get(id=id)
#     serializer = CambioEstadoEncomiendaProfesionalSerializer(objCE, fields=([]), depth=(None))
#     objCambioEstado = serializer.data
     
#     config = ConfiguracionMail.objects.get(id=1)

#     if ((objCambioEstado['encomienda']['comitente']['email'] != "") and (config.casilla!=None) and (config.plantillaEPCE!=None) and (config.activeEPCE==True)):
#         objCambioEstado['linkArchivoAdjunto'] = "http://" + settings.HOST_IP + "/expedientes/encomiendaprofesional/cambioestado/archivoadjunto/" + str(id) + "/" #if objCambioEstado['archivoAdjunto']!=None else False
#         objCambioEstado['estado_nombre'] = ['Creado', 'Datos Completados', 'Presupuesto Enviado', 'Presupuesto Aceptado', 'Pendiente de Medición', 'Medido', 'Pendiente envio de certificado CPA', 'Finalizado', 'Presupuesto Desestimado'][objCambioEstado['estado']]
#         casilla = config.casilla
#         plantilla = config.plantillaEPCE
#         SendMail([objCambioEstado['encomienda']['comitente']['email']], casilla, plantilla, objCambioEstado, mensaje)


#Envia un Email al cambiar estado de una encomienda, se le pasa el id del cambio de estado y el estado anterior 
# (para obtener la plantilla y si esta o no activado el envio de mail)
def SendMailCambioEstado(id, mensaje='', estadoAnterior=None):
    objCE = CambioEstadoEncomiendaProfesional.objects.get(id=id)
    serializer = CambioEstadoEncomiendaProfesionalSerializer(objCE, fields=([]), depth=(None))
    objCambioEstado = serializer.data
     
    config = ConfiguracionMail.objects.get(id=1)
    
    if(estadoAnterior!=None and EstadosEncomienda.objects.filter(numero=estadoAnterior).count()>0):
        estadoEncomienda = EstadosEncomienda.objects.filter(numero=estadoAnterior).first()
        if ((objCambioEstado['encomienda']['comitente']['email'] != "") and (config.casilla!=None) and (estadoEncomienda.plantilla!=None) and (estadoEncomienda.activeMail==True)):
            objCambioEstado['linkArchivoAdjunto'] = "http://" + settings.HOST_IP + "/expedientes/encomiendaprofesional/cambioestado/archivoadjunto/" + str(id) + "/" #if objCambioEstado['archivoAdjunto']!=None else False
            objCambioEstado['linkArchivoAdjunto2'] = "http://" + settings.HOST_IP + "/expedientes/encomiendaprofesional/cambioestado/archivoadjunto2/" + str(id) + "/" #if objCambioEstado['archivoAdjunto']!=None else False
            objCambioEstado['estado_nombre'] = ['Creado', 'Datos Completados', 'Presupuesto Enviado', 'Presupuesto Aceptado', 'Pendiente de Medición', 'Medido', 'Pendiente envio de certificado CPA', 'Finalizado', 'Presupuesto Desestimado'][objCambioEstado['estado']]
            casilla = config.casilla
            plantilla = estadoEncomienda.plantilla
            SendMail([objCambioEstado['encomienda']['comitente']['email']], casilla, plantilla, objCambioEstado, mensaje)

# Devuelve un archivo adjunto de la encomienda (Por el momento no se usa, los archivos se guardan en DocumentosEncomiendas)
def getArchivoAdjunto(id):
    if Exists(id):
        return EncomiendaProfesional.objects.get(id=id).archivoAdjunto
    else:
        raise ObjectDoesNotExist(id)

# Devuelve el archivo de un cambio de estado dado
def getArchivoAdjuntoCE(id):
    if CambioEstadoEncomiendaProfesional.objects.filter(id=id).exists():
        return CambioEstadoEncomiendaProfesional.objects.get(id=id).archivoAdjunto
    else:
        raise ObjectDoesNotExist(id)

# Devuelve el archivo 2 de un cambio de estado dado
def getArchivoAdjunto2CE(id):
    if CambioEstadoEncomiendaProfesional.objects.filter(id=id).exists():
        return CambioEstadoEncomiendaProfesional.objects.get(id=id).archivoAdjunto2
    else:
        raise ObjectDoesNotExist(id)

# Devuelve el ultimo nroOrden cargado en base al tipoEncomienda (el nroOrden es numero + abreviatura del tipoEncomienda)
def UltimoNroOrden(tipoEncomienda_id):
    db_query = EncomiendaProfesional.objects.filter(tipoEncomienda_id=tipoEncomienda_id).order_by('-nroOrden')
    if(db_query.count()>0):
        return({'nroOrden': db_query.first().nroOrden})
    else:
        return({'nroOrden': None})

# Lista las encomiendas con menos campos
def Select(dto_drml, user):
    db_query = EncomiendaProfesional.objects
    
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = EncomiendaProfesionalLiteSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)

# Listado "Estado Deuda": Lista las encomiendas con los movimientos de egreso en ctacte como estadoDeuda y 
# la suma de los importes aplicados a una encomienda como totalAplicado 
def ListEstadoDeuda(dto_drml, user):    
    sq_ctacte = CuentasCorrientes.objects.filter(encomiendaProfesional_id=OuterRef('pk')).values('encomiendaProfesional_id').annotate(
        total=Sum(
            Case(
                When(tipo=1, then=F('importe')),
                default=Value(0),
                output_field=FloatField()  # Aseguramos que el resultado sea flotante
            )
        )
    ).values('total')

    sq_aplicaciones = AplicacionesEncomienda.objects.filter(encomiendaProfesional_id=OuterRef('pk')).values('encomiendaProfesional_id').annotate(
        total=Sum(F('importe'), output_field=FloatField())  # Especificamos que el total es flotante
    ).values('total')

    db_query = EncomiendaProfesional.objects.annotate(
        estadoDeuda=Coalesce(Subquery(sq_ctacte[:1]), Value(0, output_field=FloatField())),  # Coalesce asegura que el resultado sea flotante
        totalAplicado=Coalesce(Subquery(sq_aplicaciones[:1]), Value(0, output_field=FloatField()))  # Coalesce asegura que el resultado sea flotante
    ).annotate(
        deudaRestante=F('estadoDeuda') - F('totalAplicado')  # Ambas son FloatField, por lo que no habrá conflictos
    )


    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)
    
    serialized = EncomiendaProfesionalEstadoDeudaSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    return DataTransferResultSet(serialized.data, int_total_rows_filtered, int_total_rows, dto_drml.page, dto_drml.pageSize)


#Generacion de pdf "Ficha de medición" con los datos de la encomienda
# def FichaEncomienda(id):
#     if Exists(id):
#         obj = EncomiendaProfesional.objects.get(id=id)
#         # serializer = EncomiendaProfesionalSerializer(obj, fields=(fields), depth=(depth))
#         # return serializer.data
        
#         response = HttpResponse(content_type='application/pdf')
#         response['Content-Disposition'] = 'inline;filename="ficha.pdf"'

#         canvas_reporte = canvas.Canvas(response, pagesize = A4)

#         fondo = ImageReader('http://' + settings.HOST_IP + '/static/public/img/fichaEncomienda.jpg')
#         canvas_reporte.drawImage(fondo, 0, -40, width=600, height=870)
        
#         pdfmetrics.registerFont(TTFont('Vera', 'Vera.ttf'))
#         canvas_reporte.setFont("Vera", 8.5)

#         #Linea 1
#         canvas_reporte.drawString(30, 757.5, obj.fechaIngreso.strftime("%d/%m/%Y"))

#         if(obj.objeto!=None):
#             canvas_reporte.drawString(93, 757.5, obj.objeto.nombre)

#         if(obj.nroPresupuesto!=None):
#             canvas_reporte.drawString(385, 757.5, obj.nroPresupuesto)

#         canvas_reporte.drawString(504, 757.5, obj.nroOrden)

#         #Linea 2
#         if(obj.comitente!=None):
#             canvas_reporte.drawString(30, 729, obj.comitente.apellido+', '+obj.comitente.nombre)
#             # canvas_reporte.drawString(330, 729, 'contacto')

#             #Linea 3 
#             if(obj.comitente.telefono!=None):
#                 canvas_reporte.drawString(30, 697, obj.comitente.telefono) 

#             if(obj.comitente.telefono2!=None):
#                 canvas_reporte.drawString(205, 697, obj.comitente.telefono2) 

#             if(obj.comitente.telefono3!=None):
#                 canvas_reporte.drawString(399, 697, obj.comitente.telefono3) 
        
        
#         #Linea 4
#         canvas_reporte.drawString(30, 666, obj.circunscripcion) 
#         canvas_reporte.drawString(115, 666, obj.sector) 
#         canvas_reporte.drawString(182, 666, obj.fraccion) 
#         canvas_reporte.drawString(244, 666, obj.quinta) 
#         canvas_reporte.drawString(317, 666, obj.macizo) 
#         canvas_reporte.drawString(386, 666, obj.manzana) 
#         canvas_reporte.drawString(456, 666, obj.lote) 
#         canvas_reporte.drawString(516, 666, obj.parcela) 

        
#         #Linea 5
#         canvas_reporte.drawString(100, 652, obj.antecedente) 

#         #Linea 6
#         canvas_reporte.drawString(108, 634, obj.observaciones) 
        
#         canvas_reporte.showPage()
#         canvas_reporte.save()
        
#         return response
#         # return canvas_reporte
#     else:
#         raise ObjectDoesNotExist(id)


def FichaEncomienda(id):
    if Exists(id):
        
        # Subconsulta para CuentasCorrientes
        sq_ctacte = CuentasCorrientes.objects.filter(encomiendaProfesional_id=OuterRef('pk')).values('encomiendaProfesional_id').annotate(
            total=Sum(
                Case(
                    When(tipo=1, then=F('importe')),
                    default=0,
                    output_field=FloatField()
                )
            )
        ).values('total')
        # Subconsulta para AplicacionesEncomienda
        sq_aplicaciones = AplicacionesEncomienda.objects.filter(encomiendaProfesional_id=OuterRef('pk')).values('encomiendaProfesional_id').annotate(
            total=Sum(F('importe'), output_field=FloatField())
        ).values('total')
        # Consulta principal con anotaciones
        obj = EncomiendaProfesional.objects.annotate(
            estadoDeuda=Coalesce(Subquery(sq_ctacte[:1]), Value(0, output_field=FloatField())),
            totalAplicado=Coalesce(Subquery(sq_aplicaciones[:1]), Value(0, output_field=FloatField()))
        ).annotate(
            deudaRestante=F('estadoDeuda') - F('totalAplicado')
        ).get(id=id)
        # serializer = EncomiendaProfesionalSerializer(obj, fields=(fields), depth=(depth))
        # return serializer.data
        print('obj= ',obj.estadoDeuda-obj.totalAplicado)
        data = {
                'pageSize': "A4",
                'titleReport': "Ficha de Medición",
                'data': {
                    'fechaIngreso': obj.fechaIngreso.strftime("%d/%m/%Y"),
                    'tipoEncomienda': obj.tipoEncomienda.nombre,
                    'nroPresupuesto': obj.nroPresupuesto,
                    'codigo': '',
                    'nroOrden': obj.nroOrden,
                    'comitente': obj.comitente.apellido+', '+obj.comitente.nombre,
                    'telefonos': obj.comitente.telefono +((', '+obj.comitente.telefono2) if (obj.comitente.telefono2) else '')+((', '+obj.comitente.telefono3) if (obj.comitente.telefono3) else ''),
                    'estadoLote': obj.estadoLote.nombre if(obj.estadoLote!=None) else '',
                    'situacionLote': obj.situacionLote.nombre if(obj.situacionLote!=None) else '',
                    'estadoDeDeuda': (obj.estadoDeuda-obj.totalAplicado),
                    'circunscripcion': obj.circunscripcion,
                    'sector': obj.sector,
                    'fraccion': obj.fraccion,
                    'quinta': obj.quinta,
                    'macizo': obj.macizo,
                    'manzana': obj.manzana,
                    'lote': obj.lote,
                    'parcela': obj.parcela,
                    'direccion': ((obj.localidad.provincia.nombre+'  -  '+obj.localidad.nombre) if(obj.localidad!=None) else '')+('   - '+obj.calle+' '+obj.numero),
                    'observaciones': obj.observaciones
                },
                # 'fields': dto_drml.fields ,
            }

        return render_to_pdf('fichaMedicion.html', data)
        # return canvas_reporte
    else:
        raise ObjectDoesNotExist(id)



def Export(dto_drml):
    db_query = EncomiendaProfesional.objects

    sq_cambioEstado = CambioEstadoEncomiendaProfesional.objects.filter(encomienda_id=OuterRef('pk'), estado=OuterRef('estado')).order_by('-fecha')
    sq_diasEstimados = DiasEstimadosEncomienda.objects.filter(encomienda_id=OuterRef('pk'), estado=OuterRef('estado'), habilitado=True).values('diasEstimados')[:1]

    db_query = db_query.annotate(
        diasEst = Coalesce(Subquery(sq_diasEstimados, output_field=IntegerField()), -1),
        cambioEst = Coalesce(Subquery(sq_cambioEstado.values('fecha')[:1], output_field=DateTimeField()), None),
        # cambioEst = Value(datetime.today(), output_field=DateTimeField()),
        comitente_nombre = Concat(F('comitente__apellido'), Value(' '), F('comitente__nombre')),
        comitente_telefonos = Concat(F('comitente__telefono'), Value(', '), F('comitente__telefono2'), Value(', '), F('comitente__telefono3')),
        domicilio = Concat(F('calle'), Value(' '), F('numero')),
        tipoEncomienda__nombre = F('tipoEncomienda__nombre'),
        objeto__nombre = F('objeto__nombre'),
    )

    db_query = db_query.annotate(
        alarma = Case(
            # Funciona en sqlite
            # When(Q(estado__lte=1) & ~Q(diasEst=-1) & Q(fechaIngreso__date__lte=(datetime.today() - timedelta(days=(0)))), then=True),
            # When(Q(estado__gt=1) & ~Q(diasEst=-1) & Q(cambioEst__date__lte=(datetime.today() - (timedelta(days=0)))), then=True),
            # Funciona en Posgress
            When(Q(estado__lte=1) & ~Q(diasEst=-1) & Q(fechaIngreso__date__lte=(datetime.today() - (timedelta(days=1) * F('diasEst')))), then=True),
            When(Q(estado__gt=1) & ~Q(diasEst=-1) & ~Q(cambioEst=None) & Q(cambioEst__date__lte=(datetime.today() - (timedelta(days=1) * F('diasEst')))), then=True),
            default=False,
            output_field=BooleanField()
        ),
    )
    
    int_total_rows = db_query.count()
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.SortList(db_query)
    int_total_rows_filtered = db_query.count()
    db_query = dto_drml.LimitList(db_query)

    return render_table_to_pdf_ew(db_query, dto_drml, EncomiendaProfesionalSerializer, 'Encomienda Profesional')
    