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
from ..controllers.controller_eventoscalendar import List, ListUsuario, Get, Create, Edit, Delete, ListUsuarioEncomienda

#App Serializers
from ..serializers import EventosCalendarSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso

@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
# @CheckPermisos("eventoscalendar_view,eventoscalendar_new")
def list(request):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="eventoscalendar_view"):
            #     raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, EventosCalendarSerializer)
            obj_result = List(dto_validator)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            # if not HasPermiso(request.user.id, permiso_nombre="eventoscalendar_new"):
            #     raise PermissionDenied

            dto_serializer = EventosCalendarSerializer(data=request.data)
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
# @CheckPermisos("eventoscalendar_edit,eventoscalendar_detail,eventoscalendar_delete")
def detail(request, id):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="eventoscalendar_detail"):
            #     raise PermissionDenied

            dto_validator = DynamicRequestModel(request, EventosCalendarSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            # if not HasPermiso(request.user.id, permiso_nombre="eventoscalendar_delete"):
            #     raise PermissionDenied

            Delete(id)
            return ValidJsonResult()
        elif request.method == "PUT":
            # if not HasPermiso(request.user.id, permiso_nombre="eventoscalendar_edit"):
            #     raise PermissionDenied

            dto_serializer = EventosCalendarSerializer(data=request.data, check_unique=False)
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

@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
# @CheckPermisos("c_usuarios_view")
def list_usuario(request):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="c_usuarios_view"):
            #     raise PermissionDenied
            idUsuario = request.user.id
            dto_validator = DynamicRequestModelList(request, EventosCalendarSerializer)
            obj_result = ListUsuario(dto_validator, idUsuario)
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

@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
# @CheckPermisos("c_usuarios_view")
def list_usuario_encomienda(request):
    try:
        if request.method == "GET":
            # if not HasPermiso(request.user.id, permiso_nombre="c_usuarios_view"):
            #     raise PermissionDenied
            idUsuario = request.user.id
            dto_validator = DynamicRequestModelList(request, EventosCalendarSerializer)
            obj_result = ListUsuarioEncomienda(dto_validator, idUsuario)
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