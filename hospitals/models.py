from django.db import models
import uuid

class Hospital(models.Model):
    HOSPITAL_TYPE_CHOICES = (
        ('public', 'Public'),
        ('private', 'Privé'),
        # ('clinic', 'Clinique'),
    )
   
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=HOSPITAL_TYPE_CHOICES)
    address = models.TextField()
    speciality = models.CharField(max_length=300)
    phone = models.CharField(max_length=20)
    email = models.EmailField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    contract_start_date = models.DateField(null=True, blank=True)
    contract_end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Disease(models.Model):    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    icon = models.CharField(max_length=20)
    category = models.CharField(max_length=20, default='other')
    description = models.TextField()
    is_covered = models.BooleanField(default=True)
    coverage_type = models.CharField(max_length=50)
    coverage_limit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.is_covered}"


class HospitalDisease(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='covered_diseases')
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name='hospitals')
    covered = models.BooleanField(default=True)
    coverage_limit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('hospital', 'disease')

    def __str__(self):
        status = "Covered" if self.covered else "Not Covered"
        return f"{self.hospital} - {self.disease} - {status}"
