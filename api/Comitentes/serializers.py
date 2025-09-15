from rest_framework import serializers
from paradigma.serializers.model_serializers import DynamicFieldsModelSerializer, RecursiveField
from .models import Comitentes, Categorias, Profesiones, Localidades, Provincias, TiposEntidades, Entidades
from Geograficas.serializers import ProvinciasSerializer, LocalidadesSerializer

from django.contrib.auth.models import User

class UserSerializer(DynamicFieldsModelSerializer):
    password = serializers.CharField(write_only=True)

    email = serializers.EmailField()
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'last_login')

class CategoriasSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = Categorias
        fields = ('id', 'nombre', 'debaja')

class ProfesionesSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = Profesiones
        fields = ('id', 'nombre', 'debaja')

class TiposEntidadesSerializer(DynamicFieldsModelSerializer):

    class Meta:
        model = TiposEntidades
        fields = ('id', 'nombre', 'debaja')

class EntidadesSerializer(DynamicFieldsModelSerializer):

    # Para mostrar información completa del tipo
    tipoEntidad_obj = TiposEntidadesSerializer(source='tipoEntidad', read_only=True)
    
    # Para que el frontend pueda hacer: tipoEntidad_id = e.tipoEntidad
    tipoEntidad = serializers.IntegerField(source='tipoEntidad.id', read_only=True)
    
    # Para escritura
    tipoEntidad_id = serializers.PrimaryKeyRelatedField(
        queryset=TiposEntidades.objects,
        source='tipoEntidad',
        write_only=True,
        required=False
    )

    class Meta:
        model = Entidades
        fields = ('id', 'nombre', 'debaja','telefono','direccion','email','tipoEntidad','tipoEntidad_obj','tipoEntidad_id')
    

class ComitentesSerializer(DynamicFieldsModelSerializer):

    user = UserSerializer(read_only=True, required=False)
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='user', required=False)

    categoria = CategoriasSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(queryset=Categorias.objects, required=False, allow_null=True, write_only=True, source='categoria')

    profesion = ProfesionesSerializer(read_only=True)
    profesion_id = serializers.PrimaryKeyRelatedField(queryset=Profesiones.objects, required=False, allow_null=True, write_only=True, source='profesion')

    provincia = ProvinciasSerializer(read_only=True)
    provincia_id = serializers.PrimaryKeyRelatedField(queryset=Provincias.objects, required=False, allow_null=True, write_only=True, source='provincia')

    localidad = LocalidadesSerializer(read_only=True)
    localidad_id = serializers.PrimaryKeyRelatedField(queryset=Localidades.objects, required=False, allow_null=True, write_only=True, source='localidad')

    entidad = EntidadesSerializer(read_only=True)
    entidad_id = serializers.PrimaryKeyRelatedField(queryset=Entidades.objects, required=False, allow_null=True, write_only=True, source='entidad')

    apellido_nombre = serializers.CharField(read_only=True)
    
    # Campo para que el frontend pueda acceder como tipoEntidad.nombre
    tipoEntidad = TiposEntidadesSerializer(source='entidad.tipoEntidad', read_only=True)

    class Meta:
        model = Comitentes
        fields = ('id', 'nombre', 'apellido', 'documento', 'telefono', 'telefono2', 'telefono3',
                    'direccion', 'provincia', 'provincia_id', 'localidad', 'localidad_id', 'categoria', 'categoria_id',
                    'profesion', 'profesion_id', 'email', 'observaciones', 'responsableIva', 'debaja', 
                    'confirmacion', 'user', 'user_id', 'apellido_nombre', 'entidad', 'entidad_id', 'tipo', 'tipoEntidad')

class GestoresSerializer(DynamicFieldsModelSerializer):
    """
    Serializer específico para Gestores (técnicos)
    """
    categoria = CategoriasSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(queryset=Categorias.objects, required=False, allow_null=True, write_only=True, source='categoria')

    profesion = ProfesionesSerializer(read_only=True)
    profesion_id = serializers.PrimaryKeyRelatedField(queryset=Profesiones.objects, required=False, allow_null=True, write_only=True, source='profesion')

    provincia = ProvinciasSerializer(read_only=True)
    provincia_id = serializers.PrimaryKeyRelatedField(queryset=Provincias.objects, required=False, allow_null=True, write_only=True, source='provincia')

    localidad = LocalidadesSerializer(read_only=True)
    localidad_id = serializers.PrimaryKeyRelatedField(queryset=Localidades.objects, required=False, allow_null=True, write_only=True, source='localidad')

    entidad = EntidadesSerializer(read_only=True)
    entidad_id = serializers.PrimaryKeyRelatedField(queryset=Entidades.objects, required=False, allow_null=True, write_only=True, source='entidad')

    apellido_nombre = serializers.CharField(read_only=True)
    
    # Campo para que el frontend pueda acceder como tipoEntidad.nombre
    tipoEntidad = TiposEntidadesSerializer(source='entidad.tipoEntidad', read_only=True)

    def create(self, validated_data):
        # Forzar tipo como 'gestor' al crear
        validated_data['tipo'] = 'gestor'
        return super().create(validated_data)

    class Meta:
        model = Comitentes
        fields = ('id', 'nombre', 'apellido', 'documento', 'telefono', 'telefono2', 'telefono3',
                    'direccion', 'provincia', 'provincia_id', 'localidad', 'localidad_id', 'categoria', 'categoria_id',
                    'profesion', 'profesion_id', 'email', 'observaciones', 'responsableIva', 'debaja', 
                    'confirmacion', 'apellido_nombre', 'entidad', 'entidad_id', 'tipo', 'tipoEntidad')


class ComitentesCtaCteSerializer(DynamicFieldsModelSerializer):

    user = UserSerializer(read_only=True, required=False)
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects, write_only=True, source='user', required=False)

    categoria = CategoriasSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(queryset=Categorias.objects, required=False, allow_null=True, write_only=True, source='categoria')

    profesion = ProfesionesSerializer(read_only=True)
    profesion_id = serializers.PrimaryKeyRelatedField(queryset=Profesiones.objects, required=False, allow_null=True, write_only=True, source='profesion')

    provincia = ProvinciasSerializer(read_only=True)
    provincia_id = serializers.PrimaryKeyRelatedField(queryset=Provincias.objects, required=False, allow_null=True, write_only=True, source='provincia')

    localidad = LocalidadesSerializer(read_only=True)
    localidad_id = serializers.PrimaryKeyRelatedField(queryset=Localidades.objects, required=False, allow_null=True, write_only=True, source='localidad')

    apellido_nombre = serializers.CharField(read_only=True)

    totalCtaCte = serializers.FloatField(read_only=True)

    class Meta:
        model = Comitentes
        fields = ('id', 'nombre', 'apellido', 'documento', 'telefono', 'telefono2', 'telefono3',
                    'direccion', 'provincia', 'provincia_id', 'localidad', 'localidad_id', 'categoria', 'categoria_id',
                    'profesion', 'profesion_id', 'email', 'observaciones', 'responsableIva', 'debaja', 
                    'confirmacion', 'user', 'user_id', 'apellido_nombre', 'totalCtaCte')


