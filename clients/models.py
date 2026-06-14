from django.db import models
from accounts.models import User
import uuid

GENDER_CHOICES = (
    ('M', 'Homme'),
    ('F', 'Femme'),
)
IDENTITY_TYPE = (
    ('passport', 'Passeport'),
    ('electeur', "Carte d'électeur"),
    ('permis', "Permis de conduire"),
)

class Client(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    unique_id = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    phoneNumber = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    address = models.TextField(null=True, blank=True)

    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    identity_card = models.ImageField(upload_to='card/', null=True, blank=True)
    identity_card_type = models.CharField(max_length=10, choices=IDENTITY_TYPE, null=True, blank=True)
    
    emergency_contact = models.CharField(max_length=100, null=True, blank=True)
    emergency_relation = models.CharField(max_length=100, null=True, blank=True)
    emergency_phoneNumber = models.CharField(max_length=20, null=True, blank=True)

    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name="agent")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.unique_id} - {self.first_name} {self.last_name}"
    

class ClientHistory(models.Model):
    ACTION_CHOICES = (
        ('creation', 'Création du compte'),
        ('update', 'Mise à jour des informations'),
        ('payment', 'Paiement effectué'),
        ('claim', 'Déclaration de sinistre'),
        ('status_change', 'Changement de statut'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.TextField()
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.client} - {self.action} - {self.created_at}"
