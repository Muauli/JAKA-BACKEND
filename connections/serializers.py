from rest_framework import serializers
from common.utils import get_db_handle

class ConnectionSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=255)
    source = serializers.CharField(max_length=255)
    target = serializers.CharField(max_length=255)
    type = serializers.CharField(max_length=50, default='customEdge', required=False)
    label = serializers.CharField(max_length=255, required=False, allow_blank=True)
    sourceHandle = serializers.CharField(max_length=50, required=False)
    targetHandle = serializers.CharField(max_length=50, required=False)
    markerEnd = serializers.JSONField(required=False)
    animated = serializers.BooleanField(default=False, required=False)
    style = serializers.JSONField(required=False)
    
    def validate(self, attrs):
        source = attrs.get('source')
        target = attrs.get('target')
        
        if source == target:
            raise serializers.ValidationError("Node cannot connect to itself")
                
        if source and target:
            db = get_db_handle()
            if not db.nodes.find_one({'id': source}):
                raise serializers.ValidationError({"source": "Source node not found"})
            
            if not db.nodes.find_one({'id': target}):
                raise serializers.ValidationError({"target": "Target node not found"})
        
        return attrs