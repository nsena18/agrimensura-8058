from django.conf.urls import url,include

from django.conf import settings
from django.conf.urls.static import static

from .resources import resources_plantillas, resources_visacionesestados, resources_visacionencomienda, resources_cambioestado

urlpatterns = [
    #PLANTILLAS VERSION 1
    url(r'^visaciones/plantillas/$', resources_plantillas.list),
    url(r'^visaciones/plantillas/(?P<id>[0-9]+)/$', resources_plantillas.detail),
    # Estados VISACIONES 
    url(r'^visaciones/estadosplantilla/$', resources_visacionesestados.list),
    url(r'^visaciones/estadosplantilla/(?P<id>[0-9]+)/$', resources_visacionesestados.detail),
    url(r'^visaciones/estadosplantilla/select/$', resources_visacionesestados.select),

     # ENCOMIENDA VISACIONES 
    url(r'^visaciones/encomienda/$', resources_visacionencomienda.list),
    url(r'^visaciones/encomienda/(?P<id>[0-9]+)/$', resources_visacionencomienda.detail),
    url(r'^visaciones/encomienda/select/$', resources_visacionencomienda.select),
    url(r'^visaciones/encomienda/profesional/(?P<id>[0-9]+)/$', resources_visacionencomienda.get_visaciones_for_encomienda),

    # OBSERVACIONES
    url(r'^visaciones/encomienda/cambioestado/(?P<id>[0-9]+)/$', resources_cambioestado.cambioestado),
    url(r'^visaciones/encomiendaprofesional/archivoadjunto/(?P<id>[0-9]+)/$', resources_cambioestado.getarchivoadjuntoce),
]

