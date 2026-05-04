from django.urls import path

from auth import views

urlpatterns = [
    path("/login", views.JwtObtain.as_view(), name="login"),
]