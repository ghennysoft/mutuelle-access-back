from django.db import models
from accounts.models import User
from clients.models import Client
from subscription.models import Subscription
import uuid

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
    agent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='added_by')
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='subs', blank=True, null=True)
    reference = models.CharField(max_length=100, unique=True)
    
    amount = models.IntegerField(default=0)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='paid')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='cash')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='client', to_field='client_id', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Payment #{self.reference} - {self.client} - {self.agent}"


class PaymentHistory(models.Model):
    ACTION_CHOICES = (
        ('DEPOT', 'Depôt'),
        ('PAYMENT', 'Payment'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='agent_history', blank=True, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    old_solde = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    new_solde = models.DecimalField(max_digits=10, decimal_places=2)
    reference = models.ForeignKey(Payment, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.agent} - {self.action} - {self.created_at}"


# class PaymentPlan(models.Model):
#     FREQUENCY_CHOICES = (
#         ('dayly', 'Journalière'),
#         ('monthly', 'Mensuel'),
#         ('annual', 'Annuel'),
#     )
    
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='payment_plan')
#     frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     start_date = models.DateField()
#     end_date = models.DateField()
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"Payment Plan for {self.client}"
