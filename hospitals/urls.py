from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HospitalViewSet, DiseaseViewSet

router = DefaultRouter()
router.register(r'hospitals', HospitalViewSet)
router.register(r'diseases', DiseaseViewSet)
# router.register(r'hospital-diseases', HospitalDiseaseViewSet)

urlpatterns = [
    path('', include(router.urls)),
]