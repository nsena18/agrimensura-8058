from django.conf.urls import url,include
from django.views.decorators.csrf import csrf_exempt
from .resources import resources_comitentes, resources_categorias, resources_profesiones, resources_tiposentidades,resources_entidades
from .views_gestores import GestoresListView, GestoresDetailView, GestoresSelectView


urlpatterns = [
    url(r'^comitentes/comitentes/$', resources_comitentes.list),
    url(r'^comitentes/comitentes/(?P<id>[0-9]+)/$', resources_comitentes.detail),
    url(r'^comitentes/usercomitentes/$', resources_comitentes.usercomitente),
    url(r'^comitentes/createusercomitente/$', resources_comitentes.createusercomitente),
    url(r'^comitentes/comitentes/select/$', resources_comitentes.select),
    url(r'^comitentes/confirmacion/(?P<id>[0-9]+)/$', resources_comitentes.confirmacion),
    url(r'^comitentes/perfilcomitente/$', resources_comitentes.perfilcomitente),
    url(r'^comitentes/listctacte/$', resources_comitentes.listCtaCte),

    url(r'^comitentes/categorias/$', resources_categorias.list),
    url(r'^comitentes/categorias/(?P<id>[0-9]+)/$', resources_categorias.detail),

    url(r'^comitentes/profesiones/$', resources_profesiones.list),
    url(r'^comitentes/profesiones/(?P<id>[0-9]+)/$', resources_profesiones.detail),
    url(r'^comitentes/profesiones/select/$', resources_profesiones.select),

    url(r'^comitentes/comitentes/completaremails/$', resources_comitentes.completarEmailAComitentes),

    url(r'^comitentes/tiposentidades/$', resources_tiposentidades.list),
    url(r'^comitentes/tiposentidades/(?P<id>[0-9]+)/$', resources_tiposentidades.detail),
    url(r'^comitentes/tiposentidades/select/$', resources_tiposentidades.select),

    url(r'^comitentes/entidades/$', resources_entidades.list),
    url(r'^comitentes/entidades/(?P<id>[0-9]+)/$', resources_entidades.detail),
    url(r'^comitentes/entidades/select/$', resources_entidades.select),
    url(r'^comitentes/entidades/listall/$', resources_entidades.listAll),

    # Gestores (Técnicos)
    url(r'^comitentes/gestores/$', GestoresListView.as_view()),
    url(r'^comitentes/gestores/(?P<gestor_id>[0-9]+)/$', GestoresDetailView.as_view()),
    url(r'^comitentes/gestores/select/$', GestoresSelectView.as_view()),

]