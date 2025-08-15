# forex/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Rate

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for the User model.
    """
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class RateSerializer(serializers.ModelSerializer):
    """
    Serializer for the Rate model.
    """
    class Meta:
        model = Rate
        # FIX: The fields are now correctly mapped to the Rate model as defined in forex/models.py.
        # It now includes 'average_rate' and 'markup_rate' instead of a single 'rate' field.
        fields = ('id', 'base_currency', 'target_currency', 'average_rate', 'markup_rate', 'timestamp')

