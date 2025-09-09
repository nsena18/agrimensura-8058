from django.conf.urls import url,include

from django.conf import settings
from django.conf.urls.static import static

from .resources import resources_plantillas, resources_visacionesestados, resources_visacionencomienda, resources_cambioestado, resources_agrupacionvisaciones, resources_controlestados
from .views_colaboradores import ColaboradoresSelectView, ColaboradorDetailView
from .views_notificaciones import (
    NotificacionesListView, NotificacionDetailView, NotificacionesAccionesView,
    ConfiguracionNotificacionesView, EstadisticasNotificacionesView
)

print("DEBUG: Cargando URLs de Visaciones...")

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

    #AGRUPACION VISACIONES PLANTILLAS 
    url(r'^visaciones/agrupacionplantillas/$', resources_agrupacionvisaciones.list),
    url(r'^visaciones/agrupacionplantillas/(?P<id>[0-9]+)/$', resources_agrupacionvisaciones.detail),
    url(r'^visaciones/getallgruposvisaciones/$', resources_agrupacionvisaciones.listAll),

     # Control Estados
    url(r'^visaciones/controlestados/$', resources_controlestados.list),
    url(r'^visaciones/controlestados/(?P<id>[0-9]+)/$', resources_controlestados.detail),
    url(r'^visaciones/controlestados/select/$', resources_controlestados.select),

    # Colaboradores
    url(r'^visaciones/colaboradores/select/$', ColaboradoresSelectView.as_view()),
    url(r'^visaciones/colaboradores/(?P<user_id>[0-9]+)/$', ColaboradorDetailView.as_view()),

    # Notificaciones
    url(r'^visaciones/notificaciones/$', NotificacionesListView.as_view()),
    url(r'^visaciones/notificaciones/(?P<notificacion_id>[0-9]+)/$', NotificacionDetailView.as_view()),
    url(r'^visaciones/notificaciones/acciones/$', NotificacionesAccionesView.as_view()),
    url(r'^visaciones/notificaciones/configuracion/$', ConfiguracionNotificacionesView.as_view()),
    url(r'^visaciones/notificaciones/estadisticas/$', EstadisticasNotificacionesView.as_view()),

]

