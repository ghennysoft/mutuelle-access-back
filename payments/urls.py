from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, DepositViewSet, PaymentHistoryViewSet

router = DefaultRouter()
router.register(r'payments', PaymentViewSet)
router.register(r'deposits', DepositViewSet)
router.register(r'payment-history', PaymentHistoryViewSet)
urlpatterns = [path('', include(router.urls))]