from django.contrib.auth.models import AbstractUser
from django.db import models
from .manager import CustomUserManager
import uuid

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrateur'),
        ('staff', 'Staff'),
        ('agent', 'Agent'),
        ('client', 'Client'),
        ('user', 'User'),
    )
    GENDER_CHOICES = (
        ('M', 'Homme'),
        ('F', 'Femme'),
    )
    IDENTITY_TYPE = (
        ('passport', 'Passeport'),
        ('electeur', "Carte d'électeur"),
        ('permis', "Permis de conduire"),
    )
    
    username = None
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    phoneNumber = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    identity_card = models.ImageField(upload_to='card/', null=True, blank=True)
    identity_card_type = models.CharField(max_length=10, choices=IDENTITY_TYPE, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    agent_id = models.CharField(max_length=25, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD  = 'email'

    REQUIRED_FIELDS = ['phoneNumber']

    objects = CustomUserManager()

    def __str__(self):
        return f'{self.email}'
