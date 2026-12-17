from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import CampaignViewSet, DonationViewSet, register

router = DefaultRouter()
router.register('campaigns', CampaignViewSet, basename='campaigns')
router.register('donations', DonationViewSet, basename='donations')

urlpatterns = [
    path('auth/token/', TokenObtainPairView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('auth/register/', register),
    path('', include(router.urls)),
]