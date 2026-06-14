from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['id'] = user.id
        token['first_name'] = user.first_name
        token['last_name'] = user.last_name
        token['email'] = user.email
        token['phoneNumber'] = user.phone
        token['date_of_birth'] = user.date_of_birth
        token['address'] = user.address
        token['gender'] = user.gender
        token['role'] = user.role
        token['profile_picture'] = user.profile_picture.url if user.profile_picture else None # Ou une url de profile_picture par défaut 
        token['identity_card'] = user.identity_card.url if user.identity_card else None # Ou une url de identity_card par défaut 
        return token


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    is_agent = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'first_name', 
                 'last_name', 'role', 'phoneNumber', 'address', 'date_of_birth',
                 'gender', 'profile_picture', 'identity_card', 'is_agent', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('created_at', 'updated_at', 'is_agent')

    def get_is_agent(self, obj):
        return hasattr(obj, 'agent')
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user
    
    def update(self, instance, validated_data):
        # Vérifier si l'utilisateur est un agent et que le rôle change
        if hasattr(instance, 'agent') and 'role' in validated_data and validated_data['role'] != 'agent':
            # Lever une exception pour informer le frontend
            raise serializers.ValidationError(
                "Cet utilisateur est un agent. Changer son rôle supprimera son statut d'agent."
            )
        
        # Gérer le mot de passe de manière conditionnelle
        password = validated_data.pop('password', None)
        if password:
            instance.set_password(password)
        
        # Mettre à jour les autres champs
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField()
    password = serializers.CharField()

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        if email and password:
            user = authenticate(email=email, password=password)
            if user:
                if user.is_active:
                    data['user'] = user
                else:
                    raise serializers.ValidationError("User account is disabled.")
            else:
                raise serializers.ValidationError("Invalid credentials, try again")
        else:
            raise serializers.ValidationError("Must include 'email' and 'password'.")
        
        return data
