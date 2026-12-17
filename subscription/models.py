from django.db import models
from accounts.models import User
from clients.models import Client
import uuid


class AssuranceType(models.Model):    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Assurance {self.name}"
    

class Package(models.Model):
    FREQUENCY_CHOICES = (
        ('daily', 'Journalier'),
        ('monthly', 'Mensuel'),
        ('annual', 'Annuel'),
    )

    CURRENCY_CHOICES = (
        ('cdf', 'CDF'),
        ('usd', 'USD'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default="daily")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    plafond = models.IntegerField()
    currency = models.CharField(max_length=10, choices=CURRENCY_CHOICES, default="cdf")
    is_active = models.BooleanField(default=True)
    assurance_type = models.ForeignKey(AssuranceType, on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Package {self.name}"
    

class Subscription(models.Model):  
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, null=True, blank=True) 
    package = models.ForeignKey(Package, on_delete=models.CASCADE, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.package.name} - {self.client.first_name} {self.client.last_name}"


class SubscriptionBeneficiary(models.Model):
    RELATIONSHIP_CHOICES = (
        ('spouse',  'Conjoint(e)'),
        ('child',   'Enfant'),
        ('parent',  'Parent'),
        ('sibling', 'Frère / Sœur'),
        ('other',   'Autre'),
    )
    GENDER_CHOICES = (('M', 'Homme'), ('F', 'Femme'))

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    subscription = models.ForeignKey(
        'Subscription', on_delete=models.CASCADE, related_name='beneficiaries'
    )
    first_name   = models.CharField(max_length=100)
    last_name    = models.CharField(max_length=100)
    profile_picture = models.ImageField(upload_to='beneficiaries/', null=True, blank=True)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    gender       = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.relationship})"
    