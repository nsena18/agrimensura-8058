import json

#Exceptions
from django.core.exceptions import (FieldDoesNotExist, FieldError,
                                    ObjectDoesNotExist, PermissionDenied,
                                    ValidationError)
#Responses
from paradigma.serializers.common import (CreatedJsonResult, InvalidJsonResult,
                                          NotFoundJsonResult,
                                          PermissionJsonResult,
                                          ValidationErrorJsonResult,
                                          ValidJsonResult, ValidJsonResultSet)
from paradigma.serializers.report_serializers import DynamicRequestModelReport
#Paradigma Requests Parsers
from paradigma.serializers.request_serializers import (DynamicRequestModel,
                                                       DynamicRequestModelList)
#auth
from rest_framework.authentication import (BasicAuthentication,
                                           TokenAuthentication)
from rest_framework.decorators import (api_view, authentication_classes,
                                       parser_classes, permission_classes)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.serializers import \
    ValidationError as SerializerValidationError

#App Controller
from ..controllers.controller_usuarios import (Create, Delete, Edit, Export,
                                               GenerarTokenForgottenPass, Get,
                                               GetPerfilToken, List,
                                               RestablecerPassToken)
#App Serializers
from ..serializers import ForgottenLoginSerializer, UserSerializer


@api_view(['GET', 'POST'])
@permission_classes((IsAuthenticated, ))
def list(request):

    try:
        if request.method == "GET":
            dto_validator = DynamicRequestModelList(request, UserSerializer)
            obj_result = List(dto_validator, request.user.is_superuser)
            return ValidJsonResult(obj_result.rows, obj_result.GetMeta())
        elif request.method == "POST":
            dto_serializer = UserSerializer(data=request.data)
            dto_serializer.is_valid(raise_exception=True)

            data = dto_serializer.validated_data
            if ('perfil' in data):
                perfil_data = data['perfil']
                data.pop('perfil', None)
            else:
                perfil_data = []
                # if(perfil_data):
                #     permisos_data = perfil_data['permisos'] if ('permisos' in perfil_data) else None
                #     perfil_data.pop('permisos', None)
                #     print('Post 3')
                #     grupos_data = perfil_data['grupos'] if ('grupos' in perfil_data) else None
                #     perfil_data.pop('grupos', None)
            permisos_data = request.data['permisos_id']
            grupos_data = request.data['grupos_id']
            obj_result = Create(data, perfil_data, grupos_data, permisos_data)
            return CreatedJsonResult(obj_result)
    except FieldError as ex:
        print(ex)
        return InvalidJsonResult(ex.args)
    except FieldDoesNotExist as ex:
        print(ex)
        return InvalidJsonResult(ex.args)
    except ValidationError as ex:
        print(ex)
        return ValidationErrorJsonResult(ex.args)
    except SerializerValidationError as ex:
        print(ex)
        return ValidationErrorJsonResult(ex.args)
    except PermissionDenied as ex:
        return PermissionJsonResult(ex.args)
    except Exception as ex:
        print(ex)
        return InvalidJsonResult(ex.args)


@api_view(['GET','PATCH'])
@permission_classes((IsAuthenticated, ))
def perfil(request):
    try:
        return detail(request._request, request.user.id)
    except Exception as ex:
        print(ex)
        return InvalidJsonResult(ex.args)

@api_view(['GET','DELETE','PATCH'])
@permission_classes((IsAuthenticated, ))
def detail(request, id):
    try:
        id = int(id)
        if request.method == "GET":
            dto_validator = DynamicRequestModel(request, UserSerializer)
            obj_result = Get(id, dto_validator.fields, dto_validator.depth)
            if 'accesosDirectos' in obj_result:
                obj_result['accesosDirectos'] = json.loads(obj_result['accesosDirectos'])
            return ValidJsonResult(obj_result)
        elif request.method == "DELETE":
            Delete(id)
            return ValidJsonResult()
        elif request.method == "PATCH":
            #custom, no dejo modificar username y email
            if 'username' in request.data:
                request.data.pop('username', None)
            # if 'email' in request.data:
            #     request.data.pop('email', None)
            if 'accesosDirectos' in request.data:
                request.data['accesosDirectos'] = json.dumps(request.data['accesosDirectos'])
            #
            dto_serializer = UserSerializer(data=request.data, partial=True)
            dto_serializer.is_valid(raise_exception=True)

            data = dto_serializer.validated_data
            perfil_data = None
            permisos_data = None
            grupos_data = None
            if 'perfil' in data.keys():
                perfil_data = data['perfil']
                data.pop('perfil', None)

                if 'grupos' in perfil_data:
                    grupos_data = perfil_data['grupos']
                    perfil_data.pop('grupos', None)

                if 'permisos' in perfil_data:
                    permisos_data = perfil_data['permisos']
                    perfil_data.pop('permisos', None)

            obj_result = Edit(id, data, perfil_data, grupos_data, permisos_data)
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
        return PermissionJsonResult(ex.args)
    except Exception as ex:
        print(ex)
        return InvalidJsonResult(ex.args)

@api_view(['POST'])
@permission_classes((IsAuthenticated, ))
def getExportToken(request):
    dto_validator = DynamicRequestModelReport(request, UserSerializer)
    return dto_validator.ReportTokenResponse()

def export(request, token):
    dto_validator = DynamicRequestModelReport(request, UserSerializer, token)
    return Export(dto_validator)

@api_view(['GET', 'POST'])
@permission_classes((AllowAny, ))
def forgotten_pass(request):
    try:
        email = request.data['email']
        dto_obj = GenerarTokenForgottenPass(email)
        if (dto_obj == '1'):
            return CreatedJsonResult({'res': dto_obj})
        elif (dto_obj == '3'):
            return InvalidJsonResult({'email': [{'code': 'invalid', 'detail' : 'El email ingresado es incorrecto'}]})
        else:
            return InvalidJsonResult({'email': [{'code': 'invalid', 'detail' : 'Error de configuracion, intentelo más tarde'}]})

    except FieldError as ex:
        return InvalidJsonResult(ex.args)
    except Exception as ex:
        return InvalidJsonResult(ex.args)


@api_view(['GET','PATCH'])
@permission_classes((AllowAny, ))
def forgotten_pass_detail(request, tokenRC):
    try:
        if request.method == "GET":
            token = tokenRC
            obj_result = GetPerfilToken(token)
            return ValidJsonResult(obj_result)
        elif request.method == "PATCH":
            token = tokenRC
            dto_validator = ForgottenLoginSerializer(data=request.data)
            dto_validator.is_valid(raise_exception=True)

            dto_obj = RestablecerPassToken(token, **dto_validator.data)
            return ValidJsonResult(dto_obj)
    except FieldError as ex:
        return InvalidJsonResult(ex.args)
    except Exception as ex:
        return InvalidJsonResult(ex.args)
