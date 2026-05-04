from rest_framework import serializers

C4_LEVELS = ("context", "container", "component", "code")

class DiagramSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=64)
    project_id = serializers.CharField(max_length=64, help_text="id project (string) yang jadi foreign key")
    name = serializers.CharField(max_length=255)
    c4_level = serializers.ChoiceField(choices=C4_LEVELS)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    updated_by = serializers.CharField(read_only=True)
