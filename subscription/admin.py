from django.contrib import admin
from .models import AssuranceType, Subscription, Package

admin.site.register(AssuranceType)
admin.site.register(Package)
admin.site.register(Subscription)
