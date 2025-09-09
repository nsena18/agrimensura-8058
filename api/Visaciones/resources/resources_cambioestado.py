
import json
import mimetypes
import os
import urllib

from django.conf import settings
#Exceptions
from django.core.exceptions import (FieldDoesNotExist, FieldError,
                                    ObjectDoesNotExist, PermissionDenied,
                                    ValidationError)
from django.http import Http404, HttpResponse
#Responses
from paradigma.serializers.common import (CreatedJsonResult, InvalidJsonResult,
                                          NotFoundJsonResult,
                                          ValidationErrorJsonResult,
                                          ValidJsonResult, ValidJsonResultSet)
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
from users.services.services_usuarios import CheckPermisos, HasPermiso

#App Controller
from ..controllers.controller_cambioestado import (CambioEstado, Get,
                                                   RestrocederEstado,
                                                   getArchivoAdjuntoCE)
#App Serializers
from ..serializers import VisacionesObservacionesSerializer


@api_view(['PUT','DELETE', 'GET'])
@permission_classes((IsAuthenticated, ))
# @CheckPermisos("encomiendaprofesional_edit")
def cambioestado(request, id):
    try:
        if request.method == "PUT":
            estado_id = request.data.get('estado_id')

            dto_serializer = VisacionesObservacionesSerializer(data=request.data, check_unique=False)
            dto_serializer.is_valid(raise_exception=True)
            data = dto_serializer.validated_data
            archivoAdjunto = [None]
            if('archivo' in request.data):
                archivoAdjunto = request.data.pop('archivo')
            # archivoAdjunto = request.data.get('archivo')
            estado_id = int(estado_id[0])
            print( estado_id)
            obj_result = CambioEstado(id, data, archivoAdjunto[0], estado_id)
            return ValidJsonResult(obj_result)
        elif request.method == "GET":
            dto_validator = DynamicRequestModel(request, VisacionesObservacionesSerializer)
            obj_result = Get(id)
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
