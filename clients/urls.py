from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClientViewSet, ClientHistoryViewSet

router = DefaultRouter()
router.register(r'clients', ClientViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('clients/<int:client_pk>/history/', ClientHistoryViewSet.as_view({'get': 'list'}), name='client-history'),
]