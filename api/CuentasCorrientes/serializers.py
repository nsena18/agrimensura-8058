from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import CuentasCorrientes, AplicacionesEncomienda, MediosDePago
from users.serializers import UserSerializer, UserLiteSerializer
from users.models import User

from Comitentes.models import Comitentes
from Comitentes.serializers import ComitentesSerializer

from Expedientes.models import EncomiendaProfesional
from Expedientes.serializers import EncomiendaProfesionalSerializer, EncomiendaProfesionalLiteSerializer


class MediosDePagoSerializer(DynamicFieldsModelSerializer):
    
    class Meta:
        model = MediosDePago
        fields = ('id', 'nombre')        


class CuentasCorrientesSerializer(DynamicFieldsModelSerializer):

    encomiendaProfesional = EncomiendaProfesionalLiteSerializer(read_only=True)
    encomiendaProfesional_id = serializers.PrimaryKeyRelatedField(queryset=EncomiendaProfesional.objects, write_only=True, source='encomiendaProfesional', allow_null=True, required=False)

    comitente = ComitentesSerializer(read_only=True)
    comitente_id = serializers.PrimaryKeyRelatedField(queryset=Comitentes.objects, write_only=True, source='comitente')

    medioDePago = MediosDePagoSerializer(read_only=True)
    medioDePago_id = serializers.PrimaryKeyRelatedField(queryset=MediosDePago.objects, write_only=True, source='medioDePago', allow_null=True, required=False)

    ingreso = serializers.FloatField(read_only=True)
    egreso = serializers.FloatField(read_only=True)
    subtotal = serializers.FloatField(read_only=True)
    
    class Meta:
        model = CuentasCorrientes
        fields = ('id', 'fecha', 'comitente', 'comitente_id', 'encomiendaProfesional', 'encomiendaProfesional_id', 'detalle', 'importe', 'tipo', 'ingreso', 'egreso', 
                    'subtotal', 'medioDePago', 'medioDePago_id')        