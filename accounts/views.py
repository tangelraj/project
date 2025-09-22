from rest_framework import generics, viewsets, status
from rest_framework.response import Response
from rest_framework import permissions
from .serializers import RegisterSerializer, LoginSerializer, ProfileSerializerV1, ProfileSerializerV2
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from .models import Profile
from rest_framework.throttling import UserRateThrottle
from rest_framework.viewsets import ModelViewSet
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from rest_framework import generics, permissions
from django.views import View

User = get_user_model()



class LoginAPIView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user_id': user.id, 'username': user.username})

# Profile viewsets (two versions)
class ProfileViewSetV1(ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializerV1
    throttle_classes = []

    def get_queryset(self):
        # user can see only own profile, admins can see all (adjust as needed)
        user = self.request.user
        if user.is_staff:
            return self.queryset
        return self.queryset.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ProfileViewSetV2(ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializerV2
    throttle_classes = []

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return self.queryset
        return self.queryset.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()

    def get_serializer_class(self):
        if self.request.version == "v2":
            return ProfileSerializerV2
        return ProfileSerializerV1
    
# --- DRF API View ---
class RegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


# --- Standard Django View ---
def RegisterView(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')  # Redirect to login page after successful registration
    else:
        form = UserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]