from django.contrib import admin
from .models import Payment, PaymentHistory, Deposit

admin.site.register(Payment)
admin.site.register(PaymentHistory)
admin.site.register(Deposit)
