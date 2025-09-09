import json

#Responses
from paradigma.serializers.common import ValidJsonResult, InvalidJsonResult, ValidJsonResultSet, ValidationErrorJsonResult, CreatedJsonResult, NotFoundJsonResult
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

#App Controller
from ..controllers.controller_cuentascorrientes import List, Get, Create, Edit, Delete, EstadoDeuda, GetEstadoDeuda, CobroAplicacion, AplicacionesComitente, TotalAplicacionesEIngresos, CapturarUltimoCobro, EliminarUltimoCobro

#App Serializers
from ..serializers import CuentasCorrientesSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso

@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("cuentascorrientes_view,cuentascorrientes_new")
def list(request):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_view"):
                raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, CuentasCorrientesSerializer)
            obj_result = List(dto_validator)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_new"):
                raise PermissionDenied

            dto_serializer = CuentasCorrientesSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            user = request.user

            obj_result = Create(data, user)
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
@CheckPermisos("cuentascorrientes_edit,cuentascorrientes_detail,cuentascorrientes_delete")
def detail(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, CuentasCorrientesSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_delete"):
                raise PermissionDenied

            Delete(id)
            return ValidJsonResult()
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_edit"):
                raise PermissionDenied

            dto_serializer = CuentasCorrientesSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            
            obj_result = Edit(id, data)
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

# @api_view(['GET'])
# @permission_classes((AllowAny, ))
# def select(request):
#     try:
#         if request.method == "GET":
#             dto_validator = DynamicRequestModelList(request, CuentasCorrientesSerializer)
#             obj_result = List(dto_validator)
#             return ValidJsonResult(obj_result.rows, obj_result.GetMeta())

#     except FieldError as ex:
#         return InvalidJsonResult(ex.args)
#     except FieldDoesNotExist as ex:
#         return InvalidJsonResult(ex.args)
#     except ValidationError as ex:
#         return ValidationErrorJsonResult(ex.args)
#     except SerializerValidationError as ex:
#         return ValidationErrorJsonResult(ex.args)
#     except PermissionDenied as ex:
#         return PermissionJsonResult()
#     except Exception as ex:
#         traceback.print_exc()
#         return InvalidJsonResult(ex.args)

@api_view(['GET','PUT','DELETE'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("cuentascorrientes_edit,cuentascorrientes_detail,cuentascorrientes_delete")
def estadoDeuda(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, CuentasCorrientesSerializer)
            obj_result = GetEstadoDeuda(id)
            return ValidJsonResult(obj_result)
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_edit"):
                raise PermissionDenied

            dto_serializer = CuentasCorrientesSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            
            obj_result = EstadoDeuda(id, data)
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

@api_view(['GET','PUT'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("cuentascorrientes_edit,cuentascorrientes_detail,cuentascorrientes_delete")
def cobroAplicacion(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, CuentasCorrientesSerializer)
            obj_result = AplicacionesComitente(id)
            return ValidJsonResult(obj_result)
            # return ValidJsonResult({'data': False})
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_edit"):
                raise PermissionDenied
            
            aplicacionesEncomienda = None
            if('aplicacionesEncomienda' in request.data):
                aplicacionesEncomienda = request.data.pop('aplicacionesEncomienda')

            dto_serializer = CuentasCorrientesSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            # data.pop('documentos',None)

            obj_result = CobroAplicacion(id, data, aplicacionesEncomienda)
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
@CheckPermisos("cuentascorrientes_edit,cuentascorrientes_detail,cuentascorrientes_delete")
def totalAplicacionesEIngresos(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_detail"):
                raise PermissionDenied

            # dto_validator = DynamicRequestModel(request, CuentasCorrientesSerializer)
            obj_result = TotalAplicacionesEIngresos(id)
            return ValidJsonResult(obj_result)
            # return ValidJsonResult({'data': False})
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


@api_view(['GET', 'DELETE'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("cuentascorrientes_edit,cuentascorrientes_detail")
def eliminarUltimoCobro(request, id_comitente):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_detail"):
                raise PermissionDenied

            # dto_validator = DynamicRequestModel(request, CuentasCorrientesSerializer)
            obj_result = CapturarUltimoCobro(id_comitente)
            return ValidJsonResult(obj_result)
            # return ValidJsonResult({'data': False})
        elif request.method == "DELETE":
            if not HasPermiso(request.user.id, permiso_nombre="cuentascorrientes_edit"):
                raise PermissionDenied
            
            obj_result = EliminarUltimoCobro(id_comitente)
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