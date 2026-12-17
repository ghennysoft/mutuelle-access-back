from django.db import models
from accounts.models import User
import uuid


class Agent(models.Model):
    GENDER_CHOICES = (
        ('M', 'Homme'),
        ('F', 'Femme'),
    )
    IDENTITY_TYPE = (
        ('passport', 'Passeport'),
        ('electeur', "Carte d'électeur"),
        ('permis', "Permis de conduire"),
    )
    GENDER_CHOICES = (
        ('M', 'Homme'),
        ('F', 'Femme'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    manager = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='agent_manager')
    agent_id = models.CharField(max_length=25, null=True, blank=True)
    email = models.EmailField(unique=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name="owner")
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)

    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    identity_card = models.ImageField(upload_to='card/', null=True, blank=True)
    identity_card_type = models.CharField(max_length=10, choices=IDENTITY_TYPE, null=True, blank=True)

    emergency_contact = models.CharField(max_length=100, null=True, blank=True)
    emergency_relation = models.CharField(max_length=100, null=True, blank=True)
    emergency_phone_number = models.CharField(max_length=20, null=True, blank=True)


    solde            = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_solde = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name="user_agent")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.agent_id} - {self.first_name} {self.last_name}"
