from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, PaymentHistoryViewSet, PaymentClientView, PaymentAgentView, PaymentAPIView

router = DefaultRouter()
router.register(r'payments', PaymentViewSet)
router.register(r'payment-history', PaymentHistoryViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('client/<str:client>/', PaymentClientView.as_view(), name='client_payment'),
    path('agent/<str:agent>/', PaymentAgentView.as_view(), name='agent_payment'),
    path('all/', PaymentAPIView.as_view(), name='payments'),
]