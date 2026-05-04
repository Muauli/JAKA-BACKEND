from django.urls import path
from .views import NodeViewSet

urlpatterns = [
    path('', NodeViewSet.as_view({
        'get': 'list',
        'post': 'create',
        'patch': 'update',
        'put': 'update',
        'delete': 'destroy'
    }), name='node-list'),
]