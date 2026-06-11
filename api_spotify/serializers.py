from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'canciones_favoritas', 'artistas_favoritos']
        read_only_fields = ['id']

    def validate_username(self, value):
        if not value or value.strip() == "":
            raise serializers.ValidationError("Introduce tu nombre de usuario")
        return value

