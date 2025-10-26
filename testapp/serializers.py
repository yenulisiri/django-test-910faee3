from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = '__all__'
        read_only_fields = ['result', 'operation']

    def validate(self, data):
        num1 = data.get('num1')
        num2 = data.get('num2')
        operation = self.context['request'].path.split('/')[-2] # Extract operation from URL

        if not isinstance(num1, (int, float)):
            raise serializers.ValidationError("num1 must be a number.")
        if not isinstance(num2, (int, float)):
            raise serializers.ValidationError("num2 must be a number.")
        if operation not in ['add', 'subtract', 'multiply', 'divide']:
            raise serializers.ValidationError("Invalid operation.")
        
        return data