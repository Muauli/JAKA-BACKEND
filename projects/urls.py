# projects/urls.py
from django.urls import path
from .views import ProjectViewSet

project_list = ProjectViewSet.as_view({
    'get': 'list',
    'post': 'create',
})
project_detail = ProjectViewSet.as_view({
    'get': 'retrieve',
    'patch': 'update',
    'put': 'update',
    'delete': 'destroy',
})

urlpatterns = [
    path('', project_list, name='project-list'),          # /api/projects/
    path('/<str:pk>', project_detail, name='project-detail'),  # /api/projects/<id>/
]
