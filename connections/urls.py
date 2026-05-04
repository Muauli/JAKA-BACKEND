from django.urls import path
from .views import ConnectionViewSet

urlpatterns = [
    path('', ConnectionViewSet.as_view({
        'get': 'list',
        'post': 'create',
        'patch': 'update',
        'put': 'update',
        'delete': 'destroy'
    }), name='connections-all'),
]