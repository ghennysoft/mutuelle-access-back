from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, PaymentPlanViewSet, PaymentView, PaymentAPIView

router = DefaultRouter()
router.register(r'payments', PaymentViewSet)
router.register(r'payment-plans', PaymentPlanViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('<str:client>/', PaymentView.as_view(), name='payment'),
    path('all/', PaymentAPIView.as_view(), name='payments'),
]