from django.contrib.auth.base_user import AbstractBaseUser
from django.db import models
from .manager import UserManager

from users.models_roles import Role


class User(AbstractBaseUser):
    username = models.CharField(max_length=255, primary_key=True)
    role_id = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(unique=True, max_length=255)

    active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now_add=True, null=True)

    created_by = models.CharField(null=True, max_length=255)
    updated_by = models.CharField(null=True, max_length=255)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email',  'phone_number']

    objects = UserManager()

    def is_superuser(self):
        return self.role_id.name == "Superadmin"

    def is_admin(self):
        return self.role_id.name == "Admin" or self.role_id.name == "Superadmin"

    def is_user(self):
        return self.role_id.name == "User"

    def is_active(self):
        return self.active

    def __str__(self):
        return self.username