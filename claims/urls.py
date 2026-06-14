from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClaimViewSet, ClaimEvidenceViewSet

router = DefaultRouter()
router.register(r'claims', ClaimViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('claims/<int:claim_pk>/evidences/', ClaimEvidenceViewSet.as_view({'get': 'list', 'post': 'create'}), name='claim-evidences'),
    path('claims/<int:claim_pk>/evidences/<int:pk>/', ClaimEvidenceViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='claim-evidence-detail'),
]