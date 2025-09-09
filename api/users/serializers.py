import json

from paradigma.serializers.model_serializers import (
    DynamicFieldsModelSerializer, RecursiveField)
from rest_framework import serializers
from rest_framework.serializers import ErrorDetail, ValidationError
from rest_framework.validators import UniqueValidator

from .models import Grupos, Perfil, Permisos, User


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    documento = serializers.CharField(required=False)

class AuthSerializer(serializers.Serializer):
    token = serializers.CharField()

class TokenPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField()

class PermisosSerializer(DynamicFieldsModelSerializer):
    id = serializers.ReadOnlyField()
    permisos = RecursiveField(many=True, read_only=True, source='permisos_set')

    padre_id = serializers.PrimaryKeyRelatedField(many=False, required=False, allow_null=True, queryset=Permisos.objects.all(), source='padre')
    permisos_id = serializers.PrimaryKeyRelatedField(many=True, required=False, allow_null=True, queryset=Permisos.objects.all(), source='permisos_set')

    class Meta:
        model = Permisos
        depth = 1  # Reduced from 2 to prevent excessive nesting
        fields = ('id', 'nombre', 'descripcion', 'padre', 'padre_id', 'permisos', 'permisos_id')
        read_only_fields = ('padre', 'permisos')

class FirstLoginSerializer(serializers.Serializer):
    actual_password = serializers.CharField()
    new_password = serializers.CharField()
    repeat_new_password = serializers.CharField()
    email = serializers.EmailField()

    def validate(self, data):
        if data['new_password'] != data['repeat_new_password']:
            raise ValidationError({'repeat_new_password': [{"code": "invalid", "detail": 'Las contraseñas no coinciden.'}]})

        return data

class ForgottenLoginSerializer(serializers.Serializer):
    new_password = serializers.CharField()
    repeat_new_password = serializers.CharField()
    user_email = serializers.EmailField()
    user_id = serializers.CharField()

    def validate(self, data):
        if data['new_password'] != data['repeat_new_password']:
            raise ValidationError({'repeat_new_password': [ErrorDetail('Las contraseñas no coinciden.','invalid'),]})

        return data

class GruposSerializer(DynamicFieldsModelSerializer):
    id = serializers.ReadOnlyField()

    permisos_id = serializers.PrimaryKeyRelatedField(many=True, required=False, allow_null=True, queryset=Permisos.objects.all(), source='permisos')

    class Meta:
        model = Grupos
        depth = 1
        fields = ('id', 'nombre', 'permisos', 'permisos_id')
        read_only_fields = ('permisos', )


class PerfilSerializer(DynamicFieldsModelSerializer):
    id = serializers.ReadOnlyField()
    grupos = GruposSerializer(many=True)
    permisos = PermisosSerializer(many=True, required=False, read_only=False)

    class Meta:
        model = Perfil
        fields = ('id', 'permisos', 'grupos', 'documento', 'accesosDirectos', 'forgottenPass')


class UserSerializer(DynamicFieldsModelSerializer):
    documento = serializers.CharField(source='perfil.documento', required=False)
    accesosDirectos = serializers.CharField(source='perfil.accesosDirectos', required=False)
    password = serializers.CharField(write_only=True)
    apellido_nombre = serializers.CharField(read_only=True)

    email = serializers.EmailField(validators=[UniqueValidator(queryset=User.objects)], allow_null=True, allow_blank=True, required=False)

    grupos = GruposSerializer(read_only=True, allow_empty=True, many=True, source='perfil.grupos')
    grupos_id = serializers.PrimaryKeyRelatedField(write_only=True, many=True, allow_empty=True, queryset=Grupos.objects, source='perfil.grupos')

    permisos = PermisosSerializer(read_only=True, allow_empty=True, many=True, source='perfil.permisos')
    permisos_id = serializers.PrimaryKeyRelatedField(write_only=True, many=True, allow_empty=True, queryset=Permisos.objects, source='perfil.permisos')

    perfil = PerfilSerializer(read_only=True)

    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    dni = serializers.CharField(required=False)

    class Meta:
        model = User
        depth = 1  # Reduced from 2 to prevent excessive nesting
        fields = ('id', 'documento', 'accesosDirectos', 'grupos', 'grupos_id', 'permisos_id', 'perfil', 'permisos',
                'username', 'apellido_nombre', 'email', 'password', 'first_name', 'last_name', 'date_joined',
                'is_active', 'is_staff', 'dni')


class UserLiteSerializer(DynamicFieldsModelSerializer):
    documento = serializers.CharField(source='perfil.documento', required=False)
    apellido_nombre = serializers.CharField(read_only=True)

    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    dni = serializers.CharField(required=False)

    class Meta:
        model = User
        depth = 2
        fields = ('id', 'documento', 'username', 'apellido_nombre', 'first_name', 'last_name', 'dni')
