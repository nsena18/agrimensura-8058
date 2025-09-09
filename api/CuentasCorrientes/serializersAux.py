from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import CuentasCorrientes, AplicacionesEncomienda
from users.serializers import UserSerializer, UserLiteSerializer
from users.models import User     

class AplicacionesEncomiendaSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = AplicacionesEncomienda
        fields = ('id', 'importe', 'fecha')

class CuentasCorrientesSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = CuentasCorrientes
        fields = ('id', 'fecha', 'detalle', 'importe', 'tipo')