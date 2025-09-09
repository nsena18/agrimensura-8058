import json
import os, mimetypes, urllib

#Responses
from paradigma.serializers.common import ValidJsonResult, InvalidJsonResult, ValidJsonResultSet, ValidationErrorJsonResult, CreatedJsonResult, NotFoundJsonResult, PermissionJsonResult
from django.core.exceptions import PermissionDenied

#Exceptions
from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist, FieldError, ValidationError
from rest_framework.serializers import ValidationError as SerializerValidationError

#auth
from rest_framework.authentication import TokenAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import api_view, authentication_classes, permission_classes, parser_classes

#Paradigma Requests Parsers
from paradigma.serializers.request_serializers import DynamicRequestModel, DynamicRequestModelList
from paradigma.serializers.report_serializers import DynamicRequestModelReport

#App Controller
from ..controllers.controller_encomiendaprofesional import List, Select, Get, Create, Edit, Delete, EditCliente, getArchivoAdjunto, UltimoNroOrden, CambioEstado, getArchivoAdjuntoCE, getArchivoAdjunto2CE, AsignarDiasEstimados, ListEstadoDeuda, FichaEncomienda, Export, RestrocederEstado

#App Serializers
from ..serializers import EncomiendaProfesionalSerializer, CambioEstadoEncomiendaProfesionalSerializer, EncomiendaProfesionalEstadoDeudaSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso

from django.http import HttpResponse, Http404
from django.conf import settings

from paradigma.parsers.formdata import FormData

from ..models import EstadosEncomienda
from django.db.models import F, Value, Q


@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("encomiendaprofesional_view,encomiendaprofesional_new")
def list(request):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_view"):
                raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, EncomiendaProfesionalSerializer)
            data_user = request.user.id
            obj_result = List(dto_validator, data_user)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_new"):
                raise PermissionDenied

            data2 = FormData(request.data)
            diasEstimadosEncomienda = None
            if'diasEstimadosEncomienda' in data2:
                diasEstimadosEncomienda = data2['diasEstimadosEncomienda']
            

            archivoAdjunto = [None]
            if('archivoAdjunto' in request.data):
                archivoAdjunto = request.data.pop('archivoAdjunto')
            
            dto_serializer = EncomiendaProfesionalSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            if 'documentos' in data2:
                data_documentos = data2['documentos']
            else:
                data_documentos = None
                
            data.pop('documentos',None)
            data.pop('documentos_encomiendas',None)
            data.pop('diasEstimadosEncomienda',None)
            data.pop('nota_ep',None)
            data.pop('alarma',None)
            data.pop('cuentacorriente_encomienda',None)
            data.pop('aplicaciones_encomienda',None)

            # user = request.user
            
            obj_result = Create(data, archivoAdjunto[0], data_documentos, diasEstimadosEncomienda)
            return CreatedJsonResult(obj_result)
    except FieldError as ex:
        return InvalidJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)

@api_view(['GET','PUT','DELETE'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("encomiendaprofesional_edit,encomiendaprofesional_detail,encomiendaprofesional_delete")
def detail(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, EncomiendaProfesionalSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_delete"):
                raise PermissionDenied

            Delete(id)
            return ValidJsonResult()
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_edit"):
                raise PermissionDenied
            
            data2 = FormData(request.data)

            archivoAdjunto = [None]
            if('archivoAdjunto' in request.data):
                archivoAdjunto = request.data.pop('archivoAdjunto')

            dto_serializer = EncomiendaProfesionalSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            if 'documentos' in data2:
                data_documentos = data2['documentos']
            else:
                data_documentos = []
            data.pop('documentos',None)
            
            obj_result = Edit(id, data, archivoAdjunto[0], data_documentos)
            return ValidJsonResult(obj_result)
        else:
            pass
    except ObjectDoesNotExist as ex:
        return NotFoundJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


#List sin permisos lado cliente
@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
def listclientes(request):
    try:
        if request.method == "GET":

            dto_validator = DynamicRequestModelList(request, EncomiendaProfesionalSerializer)
            data_user = request.user.id
            obj_result = List(dto_validator, data_user)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            data2 = FormData(request.data)

            archivoAdjunto = [None]
            if('archivoAdjunto' in request.data):
                archivoAdjunto = request.data.pop('archivoAdjunto')

            dto_serializer = EncomiendaProfesionalSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            
            if 'documentos' in data2:
                data_documentos = data2['documentos']
            else:
                data_documentos = None
            data.pop('documentos',None)
            data.pop('documentos_encomiendas',None)
            data.pop('diasEstimadosEncomienda',None)
            data.pop('nota_ep',None)
            data.pop('alarma',None)
            data.pop('cuentacorriente_encomienda',None)
            data.pop('aplicaciones_encomienda',None)

            # user = request.user
            objEstados = EstadosEncomienda.objects.filter(~Q(numero=7) & ~Q(numero=8)) #Capturo los estados para asignar los dias estimados
            diasEstimadosEncomienda = []
            for oe in objEstados:
                diasEstimadosEncomienda.append(
                    {
                        "encomienda_id": None,
                        "estado": oe.numero,
                        "diasEstimados": oe.diasEstimados,
                        "habilitado": True,
                    }
                )
            
            obj_result = Create(data, archivoAdjunto[0], data_documentos, diasEstimadosEncomienda)
            return CreatedJsonResult(obj_result)
    except FieldError as ex:
        return InvalidJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)

# Detail sin permisos lado cliente
@api_view(['GET','PUT'])#,'DELETE'])
@permission_classes((IsAuthenticated, ))
def detailclientes(request, id):
    try:
        if request.method == "GET":

            dto_validator = DynamicRequestModel(request, EncomiendaProfesionalSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "PUT":
            
            data2 = FormData(request.data)

            # dto_serializer = EncomiendaProfesionalSerializer(data=request.data, check_unique=False)
            # dto_serializer.is_valid(raise_exception=True)
            # data = dto_serializer.validated_data

            if 'documentos' in data2:
                data_documentos = data2['documentos']
            else:
                data_documentos = []
            # data.pop('documentos',None)
            
            obj_result = EditCliente(id, data_documentos)
            return ValidJsonResult(obj_result)
        else:
            pass
    except ObjectDoesNotExist as ex:
        return NotFoundJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['PUT','DELETE'])
@permission_classes((IsAuthenticated, ))
# @CheckPermisos("encomiendaprofesional_edit")
def cambioestado(request, id):
    try:
        if request.method == "PUT":
            # if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_edit"):
            #     raise PermissionDenied

            dto_serializer = CambioEstadoEncomiendaProfesionalSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            archivoAdjunto = [None]
            if('archivoAdjunto' in request.data):
                archivoAdjunto = request.data.pop('archivoAdjunto')

            archivoAdjunto2 = [None]
            if('archivoAdjunto2' in request.data):
                archivoAdjunto2 = request.data.pop('archivoAdjunto2')

            obj_result = CambioEstado(id, data, archivoAdjunto[0], archivoAdjunto2[0])
            return ValidJsonResult(obj_result)

        if request.method == "DELETE":
            obj_result = RestrocederEstado(id)
            return ValidJsonResult(obj_result)
            
        else:
            pass
    except ObjectDoesNotExist as ex:
        return NotFoundJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['GET'])
@permission_classes((AllowAny, ))
def getarchivoadjunto(request, id):
    try:
        archivo = getArchivoAdjunto(id)
        filename = os.path.join(settings.BASE_DIR, archivo.name)
        name = os.path.basename(archivo.name)

        path = urllib.request.pathname2url(filename)

        response = HttpResponse(archivo, content_type=mimetypes.MimeTypes().guess_type(path))
        response['Content-Disposition'] = 'attachment; filename="' + name + '"'

        return response
    except Exception as ex:
        return HttpResponse(status=404)


@api_view(['GET'])
@permission_classes((AllowAny, ))
def getarchivoadjuntoce(request, id): #Cambio de estado
    try:
        archivo = getArchivoAdjuntoCE(id)
        filename = os.path.join(settings.BASE_DIR, archivo.name)
        name = os.path.basename(archivo.name)

        path = urllib.request.pathname2url(filename)

        response = HttpResponse(archivo, content_type=mimetypes.MimeTypes().guess_type(path))
        response['Content-Disposition'] = 'attachment; filename="' + name + '"'

        return response
    except Exception as ex:
        return HttpResponse(status=404)

@api_view(['GET'])
@permission_classes((AllowAny, ))
def getarchivoadjunto2ce(request, id): #Cambio de estado
    try:
        archivo = getArchivoAdjunto2CE(id)
        filename = os.path.join(settings.BASE_DIR, archivo.name)
        name = os.path.basename(archivo.name)

        path = urllib.request.pathname2url(filename)

        response = HttpResponse(archivo, content_type=mimetypes.MimeTypes().guess_type(path))
        response['Content-Disposition'] = 'attachment; filename="' + name + '"'

        return response
    except Exception as ex:
        return HttpResponse(status=404)



@api_view(['GET'])
@permission_classes((IsAuthenticated, ))
def ultimoNroOrden(request, tipoEncomienda_id):
    try:
        if request.method == "GET":
            obj_result = UltimoNroOrden(tipoEncomienda_id)
            return ValidJsonResult(obj_result)
        else:
            pass
    except ObjectDoesNotExist as ex:
        return NotFoundJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['GET'])
@permission_classes((AllowAny, ))
def select(request):
    try:
        if request.method == "GET":
            dto_validator = DynamicRequestModelList(request, EncomiendaProfesionalSerializer)
            data_user = request.user.id
            obj_result = Select(dto_validator, data_user)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())

    except FieldError as ex:
        return InvalidJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        traceback.print_exc()
        return InvalidJsonResult(ex.args)

        
@api_view(['PUT'])
@permission_classes((IsAuthenticated, ))
# @CheckPermisos("encomiendaprofesional_edit")
def asignarDiasEstimados(request, id):
    try:
        if request.method == "PUT":
            # if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_edit"):
            #     raise PermissionDenied

            # dto_serializer = CambioEstadoEncomiendaProfesionalSerializer(data=request.data, check_unique=False)
            # dto_serializer.is_valid(raise_exception=True)
            # data = dto_serializer.validated_data

            diasEstimadosEncomienda = []
            if('diasEstimadosEncomienda' in request.data):
                diasEstimadosEncomienda = request.data.pop('diasEstimadosEncomienda')

            obj_result = AsignarDiasEstimados(id, diasEstimadosEncomienda)
            return ValidJsonResult(obj_result)
        else:
            pass
    except ObjectDoesNotExist as ex:
        return NotFoundJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['GET'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("encomiendaprofesional_view")
def listEstadoDeuda(request):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_view"):
                raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, EncomiendaProfesionalEstadoDeudaSerializer)
            data_user = request.user.id
            obj_result = ListEstadoDeuda(dto_validator, data_user)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
    except FieldError as ex:
        return InvalidJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['GET'])
@permission_classes((AllowAny, ))
def fichaEncomienda(request, id):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="encomiendaprofesional_detail"):
            #     raise PermissionDenied

            # dto_validator = DynamicRequestModel(request, EncomiendaProfesionalSerializer)
            obj_result = FichaEncomienda(id)
            # return ValidJsonResult(obj_result)
            return obj_result

    except ObjectDoesNotExist as ex:
        return NotFoundJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['POST'])
@permission_classes((IsAuthenticated, ))
def getExportToken(request):
    dto_validator = DynamicRequestModelReport(request, EncomiendaProfesionalSerializer)
    return dto_validator.ReportTokenResponse()

def export(request, token):
    dto_validator = DynamicRequestModelReport(request, EncomiendaProfesionalSerializer, token)
    return Export(dto_validator)     