from django.contrib.auth import get_user_model, authenticate
from rest_framework import serializers
from .models import Profile
from rest_framework.authtoken.models import Token

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email',)

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        # create token
        Token.objects.get_or_create(user=user)
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data.get('username'), password=data.get('password'))
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        data['user'] = user
        return data

# Profile serializers
class ProfileSerializerV1(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["id", "user", "bio"]

class ProfileSerializerV2(serializers.ModelSerializer):
    preferences = serializers.JSONField(default=dict)  # ensure included

    class Meta:
        model = Profile
        fields = ["id", "user", "bio", "location", "birth_date", "preferences"]

