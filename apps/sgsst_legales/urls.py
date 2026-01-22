from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import CompanyLegalRequirementViewSet

router = DefaultRouter()
router.register(r'matriz', CompanyLegalRequirementViewSet, basename='matriz_legal')

urlpatterns = [
    path('api/', include(router.urls)),
]
