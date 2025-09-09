from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import Casillas, Plantillas, ConfiguracionMail

class CasillasSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = Casillas
        fields = ('id', 'nombre', 'host', 'username', 'password', 'port')

class PlantillasSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = Plantillas
        fields = ('id', 'descripcion', 'cuerpo', 'asunto')

class ConfiguracionMailSerializer(DynamicFieldsModelSerializer):

    casilla = CasillasSerializer(read_only=True)
    casilla_id = serializers.PrimaryKeyRelatedField(queryset=Casillas.objects, required=False, allow_null=True, write_only=True, source='casilla')

    plantillaRegistroUsuario = PlantillasSerializer(read_only=True)
    plantillaRegistroUsuario_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaRegistroUsuario')

    plantillaForgottenPass = PlantillasSerializer(read_only=True)
    plantillaForgottenPass_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaForgottenPass')

    plantillaEPF = PlantillasSerializer(read_only=True)
    plantillaEPF_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaEPF')

    plantillaEPP = PlantillasSerializer(read_only=True)
    plantillaEPP_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaEPP')
    
    plantillaEPCE = PlantillasSerializer(read_only=True)
    plantillaEPCE_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaEPCE')

    plantillaCC = PlantillasSerializer(read_only=True)
    plantillaCC_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaCC')

    plantillaRUA = PlantillasSerializer(read_only=True)
    plantillaRUA_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaRUA')

    plantillaCE = PlantillasSerializer(read_only=True)
    plantillaCE_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaCE')

    plantillaCN = PlantillasSerializer(read_only=True)
    plantillaCN_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaCN')

    plantillaAE = PlantillasSerializer(read_only=True)
    plantillaAE_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaAE')

    plantillaECE = PlantillasSerializer(read_only=True)
    plantillaECE_id = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaECE')

    plantillaCUA  = PlantillasSerializer(read_only=True)
    plantillaCUA_id  = serializers.PrimaryKeyRelatedField(queryset=Plantillas.objects, required=False, allow_null=True, write_only=True, source='plantillaCUA') 

    class Meta:
        model = ConfiguracionMail
        fields = ('id', 'casilla', 'casilla_id', 'plantillaRegistroUsuario', 'plantillaRegistroUsuario_id', 'activeRegistroUsuario', 
        'plantillaForgottenPass', 'plantillaForgottenPass_id', 'activeForgottenPass', 'plantillaEPF', 'plantillaEPF_id', 'activeEPF',
        'plantillaEPP', 'plantillaEPP_id', 'activeEPP', 'plantillaEPCE', 'plantillaEPCE_id', 'activeEPCE', 
        'plantillaCC', 'plantillaCC_id', 'activeCC', 'plantillaRUA', 'plantillaRUA_id', 
        'activeRUA', 'emailRUA', 'plantillaCE', 'plantillaCE_id', 'activeCE', 'plantillaAE', 'plantillaAE_id', 'activeAE', 'diasPreviosAE',
        'activeECE', 'plantillaECE', 'plantillaECE_id', 'activeCN', 'plantillaCN', 'plantillaCN_id', 'plantillaCUA', 'plantillaCUA_id', 'activeCUA')