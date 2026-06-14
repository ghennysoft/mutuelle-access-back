from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from  django.contrib.auth import get_user_model


class CustomUserAdmin(UserAdmin):
    fieldsets = (
        (None, {'fields': ('email', 'phoneNumber', 'agent_id', 'password')}),
        (('Personnal Info'), {'fields': ('first_name', 'last_name', 'gender', 'address', 'identity_card', 'profile_picture', 'date_of_birth')}),
        (('Permissions'), {'fields': ('role', 'is_superuser', 'is_staff', 'is_active', 'groups', 'user_permissions')}),
        (('Importants dates'), {'fields': ('last_login', 'date_joined')}),
    )

    """For new User"""
    add_fieldsets =(
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phoneNumber', 'password'),
        }),
    ) 
    list_display = ('email', 'first_name', 'last_name', 'agent_id', 'phoneNumber', 'is_staff')
    search_fields = ('email', 'phoneNumber', 'first_name', 'agent_id', 'last_name')
    ordering = ('email',)


admin.site.register(get_user_model(), CustomUserAdmin)