from django.shortcuts import render
from django.http import HttpResponse
from django.http.response import JsonResponse

from api.settings import HOST_IP

def Index(request):
    version = "1.00.21"
    return render(request,'index_cliente.html',{
        "version": version,
        "AUTOR": "Paradigma S.A.",
        "DESCRIPCION": "Estudio de Agrimensura",
        "NOMBRE": "Estudio Agrimensura",
        "BASE_URL": "http://" + HOST_IP + "/"
    })

def IndexAdmin(request):
    version = "1.00.27"
    return render(request,'index_admin.html',{
        "version": version,
        "AUTOR": "Paradigma S.A.",
        "DESCRIPCION": "Estudio de Agrimensura (Administrador)",
        "NOMBRE": "Estudio Agrimensura",
        "BASE_URL": "http://" + HOST_IP + "/"
    })

def Dashboard(request):
    return JsonResponse({
        "success": True,
        "ejemplo": {
            "percent": 10,
            "value": 1,
        },
    })