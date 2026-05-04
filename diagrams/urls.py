# diagrams/urls.py
from django.urls import path
from .views import DiagramViewSet

diagram_list = DiagramViewSet.as_view({
    'get': 'list',
    'post': 'create',
})
diagram_detail = DiagramViewSet.as_view({
    'get': 'retrieve',
    'patch': 'update',
    'put': 'update',
    'delete': 'destroy',
}
)

urlpatterns = [
    path('', diagram_list, name='diagram-list'),              # /api/diagrams/
    path('/<str:pk>', diagram_detail, name='diagram-detail'), # /api/diagrams/<id>/
]
