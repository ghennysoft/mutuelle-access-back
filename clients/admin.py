from django.contrib import admin
from .models import Client, ClientHistory

admin.site.register(Client)
admin.site.register(ClientHistory)
