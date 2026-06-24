from django.contrib import admin
from .models import Payment, PaymentHistory

admin.site.register(Payment)
admin.site.register(PaymentHistory)
