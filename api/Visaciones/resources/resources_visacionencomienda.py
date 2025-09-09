import json
import traceback

#Exceptions
from django.core.exceptions import (FieldDoesNotExist, FieldError,
                                    ObjectDoesNotExist, PermissionDenied,
                                    ValidationError)
#Responses
from paradigma.serializers.common import (CreatedJsonResult, InvalidJsonResult,
                                          NotFoundJsonResult, PermissionJsonResult,
                                          ValidationErrorJsonResult,
                                          ValidJsonResult, ValidJsonResultSet)
#Paradigma Requests Parsers
from paradigma.serializers.request_serializers import (DynamicRequestModel,
                                                       DynamicRequestModelList)
#auth
#auth
from rest_framework.authentication import (BasicAuthentication,
                                           TokenAuthentication)
from rest_framework.decorators import (api_view, authentication_classes,
                                       parser_classes, permission_classes)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.serializers import \
    ValidationError as SerializerValidationError
from users.services.services_usuarios import CheckPermisos, HasPermiso

#App Controller
from ..controllers.controller_visacionesencomienda import (
    Create, Delete, Edit, Get, GetVisacionesEncomiendas, List)
#App Serializers
from ..serializers import VisacionEncomiendaSerializer


@api_view(['GET', 'POST'])
@permission_classes((AllowAny, ))
def list(request):
    try:
        if request.method == "GET":
            # Permitir acceso con cualquiera de los dos permisos
            if not (HasPermiso(request.user.id, permiso_nombre="visaciones_view") or 
                    HasPermiso(request.user.id, permiso_nombre="visaciones_new")):
                raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, VisacionEncomiendaSerializer)
            data_user = request.user.id
            obj_result = List(dto_validator, data_user)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            if not HasPermiso(request.user.id, permiso_nombre="visaciones_new"):
                raise PermissionDenied

            #proximosEstado = request.data['proximosEstado']

            dto_serializer = VisacionEncomiendaSerializer(data=request.data)

            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            # user = request.user
            print(data)
            obj_result = Create(data)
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
@permission_classes((AllowAny, ))
def detail(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="visaciones_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, VisacionEncomiendaSerializer)

            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            if not HasPermiso(request.user.id, permiso_nombre="visaciones_delete"):
                raise PermissionDenied

            Delete(id)
            return ValidJsonResult()
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="visaciones_edit"):
                raise PermissionDenied

            #proximosEstado = request.data['proximosEstado']

            dto_serializer = VisacionEncomiendaSerializer(data=request.data, check_unique=False)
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

@api_view(['GET'])
@permission_classes((AllowAny, ))
def select(request):
    try:
        if request.method == "GET":
            dto_validator = DynamicRequestModelList(request, VisacionEncomiendaSerializer)
            obj_result = List(dto_validator)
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


@api_view(['GET'])
@permission_classes((AllowAny, ))
def get_visaciones_for_encomienda(request, id):
    try:
        if request.method == "GET":
            dto_validator = DynamicRequestModelList(request, VisacionEncomiendaSerializer)
            obj_result = GetVisacionesEncomiendas(id)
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
        traceback.print_exc()
        return InvalidJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult()
    except Exception as ex:
        traceback.print_exc()
        return InvalidJsonResult(ex.args)
