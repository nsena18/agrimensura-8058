from django.conf.urls import url,include
from django.views.decorators.csrf import csrf_exempt
from .resources import resources_cuentascorrientes, resources_mediosdepago

urlpatterns = [
    url(r'^cuentascorrientes/$', resources_cuentascorrientes.list),
    url(r'^cuentascorrientes/(?P<id>[0-9]+)/$', resources_cuentascorrientes.detail),
    url(r'^cuentascorrientes/eliminarultimocobro/(?P<id_comitente>[0-9]+)/$', resources_cuentascorrientes.eliminarUltimoCobro),

    url(r'^cuentascorrientes/estadodeuda/(?P<id>[0-9]+)/$', resources_cuentascorrientes.estadoDeuda),
    url(r'^cuentascorrientes/cobroaplicacion/(?P<id>[0-9]+)/$', resources_cuentascorrientes.cobroAplicacion),
    url(r'^cuentascorrientes/totalaplicacioneseingresos/(?P<id>[0-9]+)/$', resources_cuentascorrientes.totalAplicacionesEIngresos),

    url(r'^cuentascorrientes/mediosdepago/$', resources_mediosdepago.list),
    url(r'^cuentascorrientes/mediosdepago/(?P<id>[0-9]+)/$', resources_mediosdepago.detail),    
]