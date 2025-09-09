from django.conf.urls import url,include
from django.views.decorators.csrf import csrf_exempt
from .resources import resources_estadolotes, resources_objetosdetrabajo, resources_situacionlotes, resources_encomiendaprofesional, resources_media, resources_tiposdeencomienda, resources_estadosencomienda
from Visaciones.views_colaboradores import ColaboradoresSelectView, ColaboradorDetailView

urlpatterns = [
    # Estados Lotes
    url(r'^expedientes/estadolotes/$', resources_estadolotes.list),
    url(r'^expedientes/estadolotes/(?P<id>[0-9]+)/$', resources_estadolotes.detail),
    url(r'^expedientes/estadolotes/select/$', resources_estadolotes.select),
    # Estados Encomienda
    url(r'^expedientes/estadosencomienda/$', resources_estadosencomienda.list),
    url(r'^expedientes/estadosencomienda/(?P<id>[0-9]+)/$', resources_estadosencomienda.detail),
    url(r'^expedientes/estadosencomienda/select/$', resources_estadosencomienda.select),
    # Objetos De Trabajo
    url(r'^expedientes/objetosdetrabajo/$', resources_objetosdetrabajo.list),
    url(r'^expedientes/objetosdetrabajo/(?P<id>[0-9]+)/$', resources_objetosdetrabajo.detail),
    url(r'^expedientes/objetosdetrabajo/select/$', resources_objetosdetrabajo.select),
    # Tipos de Encomienda
    url(r'^expedientes/tiposdeencomienda/$', resources_tiposdeencomienda.list),
    url(r'^expedientes/tiposdeencomienda/(?P<id>[0-9]+)/$', resources_tiposdeencomienda.detail),
    url(r'^expedientes/tiposdeencomienda/select/$', resources_tiposdeencomienda.select),
    # Situación Lotes
    url(r'^expedientes/situacionlotes/$', resources_situacionlotes.list),
    url(r'^expedientes/situacionlotes/(?P<id>[0-9]+)/$', resources_situacionlotes.detail),
    url(r'^expedientes/situacionlotes/select/$', resources_situacionlotes.select),

    # Encomienda Profesional
    url(r'^expedientes/encomiendaprofesional/$', resources_encomiendaprofesional.list),
    url(r'^expedientes/encomiendaprofesional/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.detail),
    url(r'^expedientes/encomiendaprofesional/clientes/$', resources_encomiendaprofesional.listclientes), # list sin permisos (panel cliente)
    url(r'^expedientes/encomiendaprofesional/clientes/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.detailclientes), # detail sin permisos (panel cliente)
    url(r'^expedientes/encomiendaprofesional/archivoadjunto/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.getarchivoadjunto),
    url(r'^expedientes/encomiendaprofesional/ultimonro/(?P<tipoEncomienda_id>[0-9]+)/$', resources_encomiendaprofesional.ultimoNroOrden), #devuelve el ultimo nroOrden de un tipo encomienda
    url(r'^expedientes/encomiendaprofesional/select/$', resources_encomiendaprofesional.select), # Lista sin permisos (Select)
    url(r'^expedientes/encomiendaprofesional/estadodeuda/$', resources_encomiendaprofesional.listEstadoDeuda), # List aestado deuda
    url(r'^expedientes/encomiendaprofesional/fichaencomienda/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.fichaEncomienda), # Genera ficha de medicion (pdf)

    url(r'^expedientes/encomiendaprofesional/export/$', resources_encomiendaprofesional.getExportToken),
    url(r'^expedientes/encomiendaprofesional/export/(?P<token>.*)$', resources_encomiendaprofesional.export),

    url(r'^expedientes/encomiendaprofesional/cambioestado/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.cambioestado), # Cambio de estado de una encomienda
    url(r'^expedientes/encomiendaprofesional/cambioestado/archivoadjunto/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.getarchivoadjuntoce), # Obtener archivo adjunto de un cambio de estado
    url(r'^expedientes/encomiendaprofesional/cambioestado/archivoadjunto2/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.getarchivoadjunto2ce), # Obtener archivo adjunto2 de un cambio de estado

    url(r'^expedientes/encomiendaprofesional/(?P<encomiendas_id>[0-9]+)/documento/(?P<id>[0-9]+)/$', resources_media.getDocumento), # Obtener archivo de una encomienda

    url(r'^expedientes/encomiendaprofesional/asignardiasestimados/(?P<id>[0-9]+)/$', resources_encomiendaprofesional.asignarDiasEstimados), # Dias estimados de los estados en una encomienda
    
    # Colaboradores
    url(r'^expedientes/colaboradores/select/$', ColaboradoresSelectView.as_view()),
    url(r'^expedientes/colaboradores/(?P<user_id>[0-9]+)/$', ColaboradorDetailView.as_view()),
]