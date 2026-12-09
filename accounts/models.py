from django.contrib.auth.models import AbstractUser
from django.db import models
from .manager import CustomUserManager
import uuid

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrateur'),
        ('staff', 'Staff'),
        ('manager', 'Manager'),
        ('agent', 'Agent'),
        ('client', 'Client'),
        ('user', 'User'),
    )
    
    username = None
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD  = 'email'

    REQUIRED_FIELDS = ['role']

    objects = CustomUserManager()

    def __str__(self):
        return f'{self.email}'
