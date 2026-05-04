from rest_framework import serializers
from .models import Role, User

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = [
            'id', 'name',
            'created_at', 'updated_at',
            'created_by', 'updated_by',
        ]


class UserSerializer(serializers.ModelSerializer):
    role = RoleSerializer(source='role_id', read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            'username', 'name', 'email', 'phone_number',
            'active',
            'role',
            'role_id',
            'created_at', 'updated_at',
            'created_by', 'updated_by',
        ]
        read_only_fields = ('created_at', 'updated_at')

    def create(self, validated_data):
        role = validated_data.pop('role_id', None)
        user = User.objects.create(**validated_data)
        if role is not None:
            user.role_id = role
            user.save()
        return user

    def update(self, instance, validated_data):
        role = validated_data.pop('role_id', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if role is not None:
            instance.role_id = role
        instance.save()
        return instance
