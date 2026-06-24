from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AgentViewSet, AgentView

router = DefaultRouter()
router.register(r'agents', AgentViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('<str:user>/', AgentView.as_view(), name='agent_solde'),
]