from django.contrib import admin
from django.urls import path, include
import auth.urls as auth_urls
from connections import urls as connectionUrls
from node import urls as nodeUrls

from diagrams.urls import urlpatterns as diagrams_url
from projects.urls import urlpatterns as projects_url


urlpatterns = [
    path("api", include([
        path('/admin', admin.site.urls),
        path("/auth", include(auth_urls.urlpatterns)),
        path("/nodes", include(nodeUrls)),
        path("/connections", include(connectionUrls)),
        path("/projects", include(projects_url)),
        path("/diagrams", include(diagrams_url)),
    ]))
]
