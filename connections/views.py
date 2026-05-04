from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError, NotFound
from common.utils import get_db_handle
from datetime import datetime
from generic_serializers.serializers import ResponseSerializer
from .serializers import ConnectionSerializer


class ConnectionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        connection_id = request.query_params.get('id')
        if connection_id:
            db = get_db_handle()
            connection = db.connections.find_one({'id': connection_id})
            
            if not connection:
                raise NotFound(f"Connection with id '{connection_id}' not found")

            connection['_id'] = str(connection['_id'])

            response_payload = ResponseSerializer({
                'code': 200,
                'status': 'success',
                'recordsTotal': 1,
                'data': connection,
                'error': None,
            })

            return Response(response_payload.data)

        db = get_db_handle()
        connections = list(db.connections.find().sort("created_at", -1))
        
        for conn in connections:
            conn['_id'] = str(conn['_id'])
            
        response_payload = ResponseSerializer({
            'code': 200,
            'status': 'success', 
            'recordsTotal': len(connections),
            'data': connections,
            'error': None
        })

        return Response(response_payload.data)
    def create(self, request):
        serializer = ConnectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        db = get_db_handle()
        data = serializer.validated_data
        
        if 'id' not in data:
            raise ValidationError('Field id is required')

        existing_connection = db.connections.find_one({'id': data['id']})
        if existing_connection:
            raise ValidationError(f"Connection with id '{data['id']}' already exists")
        
        existing_source_target = db.connections.find_one({
            'source': data['source'],
            'target': data['target']
        })
        if existing_source_target:
            raise ValidationError('Connection with same source and target already exists')
        
        current_time = datetime.utcnow()
        username = request.user.username
        data['created_at'] = current_time
        data['updated_at'] = current_time
        data['created_by'] = username
        data['updated_by'] = username

        try:
            result = db.connections.insert_one(data)
            if not result.inserted_id:
                return Response({
                    'code': 500,
                    'status': 'error',
                    'recordsTotal': 0,
                    'data': None,
                    'error': 'Failed to create connection'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception as e:
            return Response({
                'code': 500,
                'status': 'error',
                'recordsTotal': 0,
                'data': None,
                'error': f'Failed to create connection: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        response_payload = ResponseSerializer({
            'code': 201,
            'status': 'success',
            'recordsTotal': 1,
            'data': {"message": "Connection created successfully", "id": data['id']},
            'error': None,
        })

        return Response(response_payload.data, status=status.HTTP_201_CREATED)

    def update(self, request): 
        connection_id = request.query_params.get('id')
        if not connection_id:
            raise ValidationError({'error': 'ID is required in query parameters'})

        db = get_db_handle()
        existing_connection = db.connections.find_one({'id': connection_id})
        if not existing_connection:
            raise NotFound(f"Connection with id '{connection_id}' not found")
        
        serializer = ConnectionSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        update_data = serializer.validated_data
        update_data['updated_at'] = datetime.utcnow()
        update_data['updated_by'] = request.user.username
        
        try:
            result = db.connections.update_one(
                {'id': connection_id},
                {'$set': update_data}
            )
            if result.matched_count == 0:
                return Response({
                    'code': 404,
                    'status': 'error',
                    'recordsTotal': 0,
                    'data': None,
                    'error': 'Failed to update connection'
                }, status=status.HTTP_404_NOT_FOUND)
            
        except Exception as e:
            return Response({
                'code': 500,
                'status': 'error',
                'recordsTotal': 0,
                'data': None,
                'error': f'Failed to update connection: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        response_payload = ResponseSerializer({
            'code': 200,
            'status': 'success',
            'recordsTotal': 1,
            'data': {"message": "Connection updated successfully"},
            'error': None,
        })

        return Response(response_payload.data)

    def destroy(self, request):
        connection_id = request.query_params.get('id')
        if not connection_id:
            raise ValueError('ID is required')

        db = get_db_handle()
        result = db.connections.delete_one({'id': connection_id})

        if result.deleted_count == 0:
            return Response({
                'code': 404,
                'status': 'error',
                'recordsTotal': 0,
                'data': None,
                'error': f"Connection with id '{connection_id}' not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        response_payload = ResponseSerializer({
            'code': 200,
            'status': 'success',
            'recordsTotal': 1,
            'data': {"message": "Connection deleted successfully"},
            'error': None,
        })

        return Response(response_payload.data)