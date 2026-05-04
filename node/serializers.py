from rest_framework import serializers


class NodeSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=100)
    type = serializers.CharField(max_length=100)
    data = serializers.JSONField() 

    position = serializers.DictField(child=serializers.FloatField())
    def validate_data(self, value):
        if 'label' not in value:
            raise serializers.ValidationError("Field 'label' is required inside the 'data' object.")
        return value