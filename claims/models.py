from django.db import models
from accounts.models import User
from hospitals.models import Hospital, Disease
import uuid

class Claim(models.Model):
    STATUS_CHOICES = (
        ('submitted', 'Soumis'),
        ('under_review', 'En examen'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
        ('paid', 'Payé'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='claims')
    claim_number = models.CharField(max_length=50, unique=True)
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='claims')
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name='claims')
    date_of_incident = models.DateField()
    description = models.TextField()
    amount_claimed = models.DecimalField(max_digits=10, decimal_places=2)
    amount_approved = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    medical_report = models.FileField(upload_to='claims/reports/')
    prescription = models.FileField(upload_to='claims/prescriptions/', null=True, blank=True)
    bills = models.FileField(upload_to='claims/bills/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    notes = models.TextField(blank=True)
    submitted_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='submitted_claims')
    reviewed_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_claims')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Claim #{self.claim_number} - {self.client}"
    
    def save(self, *args, **kwargs):
        if not self.claim_number:
            last_claim = Claim.objects.order_by('id').last()
            if last_claim:
                last_id = int(last_claim.claim_number[2:])
                new_id = last_id + 1
            else:
                new_id = 1
            self.claim_number = f"CL{new_id:06d}"
        super().save(*args, **kwargs)


class ClaimEvidence(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='evidences')
    evidence_type = models.CharField(max_length=100)
    file = models.FileField(upload_to='claims/evidences/')
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Evidence for {self.claim} - {self.evidence_type}"