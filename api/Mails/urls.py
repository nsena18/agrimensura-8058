from django.conf.urls import url,include

from django.conf import settings
from django.conf.urls.static import static

from .resources import resources_casillas, resources_plantillas, resources_configuracionmail

urlpatterns = [
    url(r'^mails/plantillas/$', resources_plantillas.list),
    url(r'^mails/plantillas/(?P<id>[0-9]+)/$', resources_plantillas.detail),
    url(r'^mails/plantillas/uploadimage/$', resources_plantillas.uploadImageEmail),

    url(r'^mails/casillas/$', resources_casillas.list),
    url(r'^mails/casillas/(?P<id>[0-9]+)/$', resources_casillas.detail),

    url(r'^mails/configuracionmail/$', resources_configuracionmail.list),
    url(r'^mails/configuracionmail/(?P<id>[0-9]+)/$', resources_configuracionmail.detail),
    url(r'^mails/configuracionmail/getconfig/$', resources_configuracionmail.getconfig),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)