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
        ('credit_card', 'Carte de crédit'),
        ('debit_card', 'Carte de débit'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='added_by')
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='subs', blank=True, null=True)
    reference = models.CharField(max_length=100)
    amount = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='paid')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='cash')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='client', to_field='unique_id')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment #{self.reference} - {self.client}"
    
    def save(self, *args, **kwargs):
        if not self.reference:
            last_payment = Payment.objects.order_by('id').last()
            if last_payment:
                last_id = int(last_payment.reference[2:])
                new_id = last_id + 1
            else:
                new_id = 1
            self.reference = f"PM{new_id:06d}"
        super().save(*args, **kwargs)



class PaymentPlan(models.Model):
    FREQUENCY_CHOICES = (
        ('monthly', 'Mensuel'),
        ('quarterly', 'Trimestriel'),
        ('semiannual', 'Semestriel'),
        ('annual', 'Annuel'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payment_plan')
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment Plan for {self.client}"
