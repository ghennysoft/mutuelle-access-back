from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CoreView

# router = DefaultRouter()
# router.register(r'core', ClaimViewSet)

urlpatterns = [
    # path('', include(router.urls)),
    path('', CoreView.as_view(), name='core'),
]