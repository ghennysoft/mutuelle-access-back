from django.db import models
from accounts.models import User
from clients.models import Client
from agents.models import Agent
from subscription.models import Subscription
import uuid


class Deposit(models.Model):
    SOURCE_CHOICES = (
        ('admin_to_manager', 'Admin → Manager'),
        ('manager_to_agent', 'Manager → Agent'),
    )

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source       = models.CharField(max_length=30, choices=SOURCE_CHOICES)
    beneficiary  = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='deposits_received')
    initiated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='deposits_initiated')
    amount       = models.DecimalField(max_digits=12, decimal_places=2)
    old_solde    = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    new_solde    = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reference    = models.CharField(max_length=50, unique=True)
    method       = models.CharField(max_length=20, default='cash')
    note         = models.CharField(max_length=255, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference} · {self.amount} → {self.beneficiary}"

    
class Payment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'En attente'),
        ('paid', 'Payé'),
        ('overdue', 'En retard'),
        ('cancelled', 'Annulé'),
        ('refunded', 'Remboursé'),
    )
    
    METHOD_CHOICES = (
        ('cash', 'Espèces'),
        ('bank_transfer', 'Virement bancaire'),
        ('mobile_money', 'Mobile Money'),
        ('bank_card', 'Carte bancaire'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='client', to_field='client_id', blank=True, null=True)
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='added_by_agent', blank=True, null=True)
    manager = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='payment_manager', blank=True, null=True)
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='subs', blank=True, null=True)
    reference = models.CharField(max_length=100, unique=True)
    
    # Montants
    amount = models.IntegerField(default=0, help_text="Montant total déposé par le client (100%)")
    charge_amount = models.IntegerField(default=0, editable=False, help_text="Frais de prise en charge (65,00%)")
    platform_amount = models.IntegerField(default=0, editable=False, help_text="Part plateforme (20,00%)")
    agent_commission = models.IntegerField(default=0, editable=False, help_text="Commission agent (12,00%)")
    manager_commission = models.IntegerField(default=0, editable=False, help_text="Commission manager (3,00%)")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='paid')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='cash')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment #{self.reference} - {self.amount} (Agent: {self.agent_commission})"


class PaymentHistory(models.Model):
    ACTION_CHOICES = (
        ('DEPOT', 'Depôt'),
        ('PAYMENT', 'Payment'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='agent_history', blank=True, null=True)
    manager = models.ForeignKey(User, on_delete=models.CASCADE, related_name='manager_history', blank=True, null=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='client_history', blank=True, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    old_solde = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    new_solde = models.DecimalField(max_digits=10, decimal_places=2)
    reference = models.ForeignKey(Payment, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.agent} - {self.action} - {self.created_at}"
