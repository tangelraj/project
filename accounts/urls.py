from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProfileViewSet, LoginView, RegisterAPIView, LoginAPIView, RegisterView

# Router for v1 (basic profile)
router_v1 = DefaultRouter()
router_v1.register(r'profiles', ProfileViewSet, basename='profile-v1')

# Router for v2 (advanced profile)
router_v2 = DefaultRouter()
router_v2.register(r'profiles', ProfileViewSet, basename='profile-v2')

urlpatterns = [
    # API URLs
    path('api/register/', RegisterAPIView.as_view(), name='api-register'),
    path('api/login/', LoginAPIView.as_view(), name='api-login'),
    path('register/', RegisterView, name='register'),
    path('login/', LoginView.as_view(), name='login'),

]
