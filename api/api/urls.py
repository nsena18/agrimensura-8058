from django.conf.urls import url,include
from rest_framework.urlpatterns import format_suffix_patterns
from rest_framework.authtoken import views as authviews

from django.views.decorators.csrf import csrf_exempt

urlpatterns = [
    url(r'^', include('users.urls')),
    url(r'^', include('main.urls')),
    url(r'^', include('config.urls')),
    url(r'^', include('Mipanel.urls')),
    url(r'^', include('Comitentes.urls')),
    url(r'^', include('Geograficas.urls')),
    url(r'^', include('Expedientes.urls')),
    url(r'^', include('Mails.urls')),
    url(r'^', include('CuentasCorrientes.urls')),
    url(r'^', include('Visaciones.urls')),
    #url(r'^', include('Ejemplo.urls')),
]

urlpatterns = format_suffix_patterns(urlpatterns)

""" from django.urls import path, include  # Cambia django.conf.urls por django.urls
from rest_framework.urlpatterns import format_suffix_patterns
from rest_framework.authtoken import views as authviews

from django.views.decorators.csrf import csrf_exempt

urlpatterns = [
    path('', include('users.urls')),
    path('', include('main.urls')),
    path('', include('config.urls')),
    path('', include('Mipanel.urls')),
    path('', include('Comitentes.urls')),
    path('', include('Geograficas.urls')),
    path('', include('Expedientes.urls')),
    path('', include('Mails.urls')),
    path('', include('CuentasCorrientes.urls')),
    # path('', include('Ejemplo.urls')),  # Si lo necesitas, descomenta esta línea.
]

urlpatterns = format_suffix_patterns(urlpatterns)
 """