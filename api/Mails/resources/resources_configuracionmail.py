import json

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
from ..controllers.controller_configuracionmail import List, Get, Create, Edit, Delete, Export, GetConfig

#App Serializers
from ..serializers import ConfiguracionMailSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso

@api_view(['GET', 'PUT'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("email_configuracionmail_view, email_configuracionmail_new")
def list(request):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="email_configuracionmail_view"):
            #     raise PermissionDenied
            
            obj_result = GetConfig()
            return ValidJsonResult(obj_result)
        elif request.method == "PUT":
            dto_serializer = ConfiguracionMailSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            obj_result = Edit(1, data, request.user)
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
@CheckPermisos("email_configuracionmail_detail, email_configuracionmail_edit, email_configuracionmail_delete")
def detail(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="email_configuracionmail_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, ConfiguracionMailSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            if not HasPermiso(request.user.id, permiso_nombre="email_configuracionmail_delete"):
                raise PermissionDenied

            Delete(id)
            return ValidJsonResult()
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="email_configuracionmail_edit"):
                raise PermissionDenied

            dto_serializer = ConfiguracionMailSerializer(data=request.data, check_unique=False)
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


@api_view(['POST'])
@permission_classes((IsAuthenticated, ))
def getExportToken(request):
    dto_validator = DynamicRequestModelReport(request, ConfiguracionMailSerializer)
    return dto_validator.ReportTokenResponse()

def export(request, token):
    dto_validator = DynamicRequestModelReport(request, ConfiguracionMailSerializer, token)
    return Export(dto_validator)


@api_view(['GET'])
@permission_classes((AllowAny, ))
def getconfig(request):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="email_configuracionmail_view"):
            #     raise PermissionDenied
            
            obj_result = GetConfig()
            return ValidJsonResult(obj_result)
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