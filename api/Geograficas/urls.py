from django.conf.urls import url,include
from django.views.decorators.csrf import csrf_exempt

from .resources import resources_provincias, resources_localidades

urlpatterns = [
    url(r'^geograficas/provincias/$', resources_provincias.list),
    url(r'^geograficas/provincias/(?P<id>[0-9]+)/$', resources_provincias.detail),
    url(r'^geograficas/provincias/select/$', resources_provincias.select),
    
    url(r'^geograficas/localidades/$', resources_localidades.list),
    url(r'^geograficas/localidades/(?P<id>[0-9]+)/$', resources_localidades.detail),
    url(r'^geograficas/localidades/select/$', resources_localidades.select),
]