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

from ..serializers import DocumentosEncomiendasSerializer
from ..services.services_media import check_key
from ..controllers.controller_media import GetDocumento

from django.http import HttpResponse, Http404
from users.services.services_usuarios import CheckPermisos, HasPermiso

@api_view(['GET'])
@permission_classes((AllowAny, ))
#@CheckPermisos("encomiendas_encomiendas_documento")
def getDocumento(request, id, encomiendas_id):
    try:
        if request.method == "GET":
            #Momentaneamente queda removido checkeo de permisos. Existe un inconveniente en cuanto a generar el fichero correctamente desde JS
            #if not HasPermiso(request.user.id, permiso_nombre="encomiendas_encomiendas_documento"):
            #    raise PermissionDenied
            hash = request.GET.get('hash')
            if not hash:
                return HttpResponse(status=401)
            obj_result = GetDocumento(id, encomiendas_id)
            if check_key(hash, obj_result.key):
                file = obj_result.archivo
                filename = os.path.basename(file.path)

                mime = mimetypes.MimeTypes()
                url = urllib.request.pathname2url(filename)
                mime_type = mime.guess_type(url)

                response = HttpResponse(file, content_type=mime_type)
                response['Content-Disposition'] = 'attachment; filename=%s' % filename
                return response
            else:
                return HttpResponse(status=401)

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
