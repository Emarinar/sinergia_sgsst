from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import RiskAssessmentViewSet

router = DefaultRouter()
router.register(r'ipvr', RiskAssessmentViewSet, basename='ipvr')

urlpatterns = [
    path('api/', include(router.urls)),
]
