from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer
from rest_framework import serializers
from django.urls import reverse
from rest_framework.exceptions import ValidationError


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {'num1': 10.5, 'num2': 20.3}
        self.invalid_data = {'num1': 'abc', 'num2': 15.0}

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        serializer.context['request'] = type('obj', (object,), {'path': '/add/'})() # Mock the request
        self.assertTrue(serializer.is_valid())

    def test_serializer_invalid_data(self):
        serializer = CalculationSerializer(data=self.invalid_data)
        serializer.context['request'] = type('obj', (object,), {'path': '/add/'})() # Mock the request
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_serializer_validation_invalid_operation(self):
        serializer = CalculationSerializer(data={'num1': 10, 'num2': 5})
        serializer.context['request'] = type('obj', (object,), {'path': '/invalid/'})()  # Mock request
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        self.assertEqual(context.exception.detail[0], "Invalid operation.")

    def test_serializer_create(self):
        serializer = CalculationSerializer(data={'num1': 5, 'num2': 10, 'operation': 'add', 'result': 15})
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 5.0)
        self.assertEqual(calculation.num2, 10.0)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.0)