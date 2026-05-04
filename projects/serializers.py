from rest_framework import serializers

class ProjectSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=64)
    name = serializers.CharField(max_length=255)
    owner = serializers.CharField(max_length=255, help_text="username pemilik project (pk users_user)")

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    updated_by = serializers.CharField(read_only=True)
    slug = serializers.CharField(read_only=True)