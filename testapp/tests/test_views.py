from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user) # Needed to avoid permission errors

    def test_add_endpoint_positive(self):
        url = reverse('add')
        data = {'num1': 10.5, 'num2': 20.3}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 30.8)
        self.assertEqual(response.data['operation'], 'add')

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 20.3)
        self.assertEqual(calculation.result, 30.8)
        self.assertEqual(calculation.operation, 'add')

    def test_add_endpoint_negative(self):
        url = reverse('add')
        data = {'num1': 'abc', 'num2': 15.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data) # Ensure validation error is returned

        self.assertEqual(Calculation.objects.count(), 0)

        url = reverse('add')
        data = {'num1': 7.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_subtract_endpoint_positive(self):
        url = reverse('subtract')
        data = {'num1': 10.5, 'num2': 3.2}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)
        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 3.2)
        self.assertEqual(calculation.result, 7.3)
        self.assertEqual(calculation.operation, 'subtract')
    
    def test_subtract_endpoint_negative(self):
        url = reverse('subtract')
        data = {'num1': 10.5, 'num2': 'invalid_text'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_multiply_endpoint_positive(self):
        url = reverse('multiply')
        data = {'num1': 12.34, 'num2': 5.67}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 70.0678)  # Django rounds by default
        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 12.34)
        self.assertEqual(calculation.num2, 5.67)
        self.assertEqual(calculation.result, 70.0678)
        self.assertEqual(calculation.operation, 'multiply')

    def test_multiply_endpoint_negative(self):
        url = reverse('multiply')
        data = {'num1': 'invalid', 'num2': 5.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)
        
    def test_divide_endpoint_positive(self):
        url = reverse('divide')
        data = {'num1': 10.0, 'num2': 2.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 2.0)
        self.assertEqual(calculation.result, 5.0)
        self.assertEqual(calculation.operation, 'divide')

    def test_divide_endpoint_division_by_zero(self):
        url = reverse('divide')
        data = {'num1': 15.0, 'num2': 0.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, {'error': 'Cannot divide by zero.'})
        self.assertEqual(Calculation.objects.count(), 0)

    def test_clear_endpoint(self):
        Calculation.objects.create(num1=10, num2=5, operation='add', result=15)
        Calculation.objects.create(num1=20, num2=3, operation='subtract', result=17)

        url = reverse('clear')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'message': 'Calculator cleared.'})

        self.assertEqual(Calculation.objects.count(), 1)
        clear_record = Calculation.objects.first()
        self.assertEqual(clear_record.operation, 'clear')
        self.assertEqual(clear_record.result, 0.0)

    def test_result_endpoint(self):
        Calculation.objects.create(num1=10, num2=5, operation='add', result=15)
        url = reverse('result')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'result': 15.0})

        Calculation.objects.all().delete()  # Clear all calculations
        url = reverse('result')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'result': 0.0})

    def test_result_endpoint_multiple_calculations(self):
        Calculation.objects.create(num1=1, num2=2, operation='add', result=3)
        Calculation.objects.create(num1=5, num2=2, operation='multiply', result=10)
        url = reverse('result')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'result': 10.0})