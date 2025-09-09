from django.conf.urls import url,include
from django.views.decorators.csrf import csrf_exempt
from .resources import resources_notas, resources_tipoeventos, resources_eventoscalendar

urlpatterns = [
    url(r'^notas/$', resources_notas.list),
    url(r'^notas/(?P<id>[0-9]+)/$', resources_notas.detail),

    url(r'^tipoeventos/$', resources_tipoeventos.list),
    url(r'^tipoeventos/(?P<id>[0-9]+)/$', resources_tipoeventos.detail),
    url(r'^tipoeventos/select/$', resources_tipoeventos.select),

    url(r'^eventoscalendar/$', resources_eventoscalendar.list),
    url(r'^eventoscalendar/(?P<id>[0-9]+)/$', resources_eventoscalendar.detail),
    url(r'^eventoscalendar/usuario/$', resources_eventoscalendar.list_usuario),
    url(r'^eventoscalendar/usuarioencomienda/$', resources_eventoscalendar.list_usuario_encomienda),
]