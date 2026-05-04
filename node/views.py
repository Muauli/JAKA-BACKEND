from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError, NotFound
from common.utils import get_db_handle
from generic_serializers.serializers import ResponseSerializer
from .serializers import NodeSerializer
from datetime import datetime

class NodeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        node_id = request.query_params.get('id')  
        
        if node_id:
            db = get_db_handle()
            node = db.nodes.find_one({'id': node_id})
            if not node:
                raise NotFound(f"Node with id '{node_id}' not found")

            node['_id'] = str(node['_id'])

            response_payload = ResponseSerializer({
                'code': 200,
                'status': 'success',
                'recordsTotal': 1,
                'data': node,
                'error': None,
            })

            return Response(response_payload.data)

        db = get_db_handle()
        nodes = list(db.nodes.find().sort("created_at", -1))
        
        for node in nodes:
            node['_id'] = str(node['_id'])
            
        response_payload = ResponseSerializer({
            'code': 200,
            'status': 'success', 
            'recordsTotal': len(nodes),
            'data': nodes,
            'error': None
        })

        return Response(response_payload.data)
    
    def create(self, request):
        serializer = NodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        db = get_db_handle()
        data = serializer.validated_data
        
        if 'id' not in data:
            raise ValidationError('Field id is required')
        
        existing_node = db.nodes.find_one({'id': data['id']})
        if existing_node:
            raise ValidationError(f"Node with id '{data['id']}' already exists")

        current_time = datetime.utcnow()
        username = request.user.username
        data['created_at'] = current_time
        data['updated_at'] = current_time
        data['created_by'] = username
        data['updated_by'] = username

        try:
            result = db.nodes.insert_one(data)
            if not result.inserted_id:
                return Response({
                    'code': 500, 'status': 'error', 'recordsTotal': 0,
                    'data': None, 'error': 'Failed to create node'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception as e:
            return Response({
                'code': 500, 'status': 'error', 'recordsTotal': 0,
                'data': None, 'error': f'Failed to create node: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        response_payload = ResponseSerializer({
            'code': 201,
            'status': 'success',
            'recordsTotal': 1,
            'data': {"message": "Node created successfully", "id": data['id']},
            'error': None,
        })

        return Response(response_payload.data, status=status.HTTP_201_CREATED)

    def update(self, request):
        node_id = request.query_params.get('id')
        if not node_id:  
            raise ValueError('ID is required')
    
        db = get_db_handle()
        existing_node = db.nodes.find_one({'id': node_id}) 
        if not existing_node:
            raise NotFound(f"Node with id '{node_id}' not found")
        
        serializer = NodeSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        update_data = serializer.validated_data
        update_data['updated_at'] = datetime.utcnow()
        update_data['updated_by'] = request.user.username
        
        try:
            result = db.nodes.update_one(
                {'id': node_id}, 
                {'$set': update_data}
            )
            if result.matched_count == 0:
                return Response({
                    'code': 404, 'status': 'error', 'recordsTotal': 0,
                    'data': None, 'error': 'Failed to update node'
                }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'code': 500, 'status': 'error', 'recordsTotal': 0,
                'data': None, 'error': f'Failed to update node: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        response_payload = ResponseSerializer({
            'code': 200,
            'status': 'success',
            'recordsTotal': 1,
            'data': {"message": "Node updated successfully"},
            'error': None,
        })

        return Response(response_payload.data)

    def destroy(self, request):
        node_id = request.query_params.get('id')
        if not node_id:  
            raise ValueError('ID is required')
    
        db = get_db_handle()
        result = db.nodes.delete_one({'id': node_id})

        if result.deleted_count == 0:
            return Response({
                'code': 204, 'status': 'error', 'recordsTotal': 0,
                'data': None, 'error': f"Node with id '{request.query_params['id']}' not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        response_payload = ResponseSerializer({
            'code': 200,
            'status': 'success',
            'recordsTotal': 1,
            'data': {"message": "Node deleted successfully"},
            'error': None,
        })

        return Response(response_payload.data)