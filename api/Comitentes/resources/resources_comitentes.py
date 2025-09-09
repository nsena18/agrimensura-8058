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
from ..controllers.controller_comitentes import List, Get, Create, Edit, Delete, CreateUserComitente, GetComitenteUsuario, Confirmacion, ListCtaCte, CompletarEmailAComitentes

#App Serializers
from ..serializers import ComitentesSerializer, ComitentesCtaCteSerializer
from users.services.services_usuarios import CheckPermisos, HasPermiso
from users.serializers import UserSerializer

from Comitentes.models import Comitentes

@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
@CheckPermisos("comitentes_view,comitentes_new")
def list(request):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_view"):
                raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, ComitentesSerializer)
            data_user = request.user.id
            obj_result = List(dto_validator, data_user)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_new"):
                raise PermissionDenied

            dto_serializer = ComitentesSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            # user = request.user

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
@permission_classes((IsAuthenticated, ))
@CheckPermisos("comitentes_edit,comitentes_detail,comitentes_delete")
def detail(request, id):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_detail"):
                raise PermissionDenied

            dto_validator = DynamicRequestModel(request, ComitentesSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_delete"):
                raise PermissionDenied

            Delete(id)
            return ValidJsonResult()
        elif request.method == "PUT":
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_edit"):
                raise PermissionDenied

            dto_serializer = ComitentesSerializer(data=request.data, check_unique=False)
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


@api_view(['GET','PUT'])
@permission_classes((IsAuthenticated, ))
def perfilcomitente(request):
    try:
        if request.method == "GET":
            if(Comitentes.objects.filter(user_id=request.user.id).exists()):
                id = Comitentes.objects.get(user_id=request.user.id).id
                dto_validator = DynamicRequestModel(request, ComitentesSerializer)
                obj_result = Get(id, dto_validator.fields, dto_validator.depth)
                return ValidJsonResult(obj_result)
            else:
                raise PermissionJsonResult()

        elif request.method == "PUT":
        
            if(Comitentes.objects.filter(user_id=request.user.id).exists()):
                id = Comitentes.objects.get(user_id=request.user.id).id
                dto_serializer = ComitentesSerializer(data=request.data, check_unique=False)
                dto_serializer.is_valid(raise_exception=True)
                data = dto_serializer.validated_data
                
                obj_result = Edit(id, data)
                return ValidJsonResult(obj_result)

            else:
                raise PermissionJsonResult()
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


@api_view(['POST', 'GET'])
@permission_classes((IsAuthenticated, ))
def usercomitente(request):
    try:
        if request.method == "GET":
            obj_result = GetComitenteUsuario(request.user.id)
            if(obj_result==False):
                return CreatedJsonResult(obj_result)
            else:
                return ValidJsonResult(obj_result)
        elif request.method == "POST":

            dto_serializer = UserSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            obj_result = CreateUserComitente(data)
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


@api_view(['POST'])
@permission_classes((AllowAny, ))
def createusercomitente(request):
    try:
        if request.method == "POST":

            dto_serializer = UserSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data

            obj_result = CreateUserComitente(data)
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


@api_view(['GET'])
@permission_classes((AllowAny, ))
def select(request):
    try:
        if request.method == "GET":
            dto_validator = DynamicRequestModelList(request, ComitentesSerializer)
            data_user = request.user.id
            obj_result = List(dto_validator, data_user)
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
def confirmacion(request, id):
    try:
        if request.method == "PUT":
            obj_result = Confirmacion(id)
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
@CheckPermisos("comitentes_view,comitentes_new")
def listCtaCte(request):
    try:
        if request.method == "GET":
            if not HasPermiso(request.user.id, permiso_nombre="comitentes_view"):
                raise PermissionDenied

            dto_validator = DynamicRequestModelList(request, ComitentesCtaCteSerializer)
            data_user = request.user.id
            obj_result = ListCtaCte(dto_validator, data_user)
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
def completarEmailAComitentes(request):
    try:
        if request.method == "GET":
            CompletarEmailAComitentes()
            return ValidJsonResult(True)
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