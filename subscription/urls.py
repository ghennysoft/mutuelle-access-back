from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SubscriptionViewSet, PackageViewSet, SubscriptionView

router = DefaultRouter()
router.register(r'subscriptions', SubscriptionViewSet)
router.register(r'packages', PackageViewSet)

urlpatterns = [
    path('', include(router.urls)),    
    path('<str:client>/', SubscriptionView.as_view(), name='subscription'),
]