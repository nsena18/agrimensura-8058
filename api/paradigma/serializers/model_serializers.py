from rest_framework import serializers
from rest_framework.validators import UniqueValidator

class DynamicFieldsModelSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        fields = kwargs.pop('fields', None)
        check_unique = kwargs.pop('check_unique', None)
        depth = kwargs.pop('depth', None)
        partial = kwargs['partial'] if 'partial' in kwargs else False

        depthModified = False


        if type(depth) == int:
            if depth > 10:
                depth = 10
            self.Meta.depth = depth
            depthModified = True


        super(DynamicFieldsModelSerializer, self).__init__(*args, **kwargs)

        if depthModified:
            _fields = [str(field) for field in self.fields]
            for field in _fields:
                if issubclass(type(self.fields[field]), DynamicFieldsModelSerializer):
                    if depth == 0:
                        _model = self.fields[field].Meta.model
                        self.fields.pop(field)
                        self.fields[field + "_id"] = serializers.PrimaryKeyRelatedField(queryset=_model)
                    else:
                        _type = type(self.fields[field])
                        self.fields[field] = _type(depth=depth-1)

        if fields is not None and len(fields) > 0:
            allowed = set(fields)
            existing = set(self.fields)
            for field_name in existing - allowed:
                self.fields.pop(field_name)

        if not check_unique:
            DisableUniqueValidation(self.fields)

        if partial:
            SetPartialValidation(self.fields)


def SetPartialValidation(fields):
    for field in fields:
        if issubclass(type(fields[field]), DynamicFieldsModelSerializer):
            fields[field].partial = True
            if ('_fields' in fields[field]): DisableUniqueValidation(fields[field]._fields)
            if ('fields' in fields[field]): DisableUniqueValidation(fields[field].fields)

def DisableUniqueValidation(fields):
    for field in fields:
        validators = []
        for validator in fields[field].validators:
            if type(validator) != UniqueValidator:
                validators.append(validator)
        fields[field].validators = validators

        if issubclass(type(fields[field]), DynamicFieldsModelSerializer):
            if ('_fields' in fields[field]): DisableUniqueValidation(fields[field]._fields)
            if ('fields' in fields[field]): DisableUniqueValidation(fields[field].fields)


class RecursiveField(serializers.Serializer):
    def to_representation(self, value):
        serializer = None
        if self.parent.parent != None:
            serializer = self.parent.parent.__class__(value, context=self.context)
        else:
            serializer = self.parent.__class__(value, context=self.context)
        return serializer.data
