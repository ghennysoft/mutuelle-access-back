from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls')),
    path('api/auth/', include('accounts.urls')),
    path('api/core/', include('core.urls')),
    path('api/subscriptions/', include('subscription.urls')),
    path('api/claims/', include('claims.urls')),
    path('api/payments/', include('payments.urls')),
    path('api/hospitals/', include('hospitals.urls')),
    path('api/agents/', include('agents.urls')),
    path('api/clients/', include('clients.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)