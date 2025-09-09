from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import Provincias, Localidades
from rest_framework import serializers

# Serializadores
class ProvinciasSerializer(DynamicFieldsModelSerializer):
   
    class Meta:
        model = Provincias
        fields = ('id', 'nombre')


class LocalidadesSerializer(DynamicFieldsModelSerializer):
    provincia = ProvinciasSerializer(read_only=True)
    provincia_id = serializers.PrimaryKeyRelatedField(queryset=Provincias.objects, write_only=True, source='provincia')
    
    class Meta:
        model = Localidades
        fields = ('id','nombre','codigoPostal','provincia','provincia_id')