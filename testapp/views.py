from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculationAPIView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = CalculationSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = kwargs.get('operation')

            if operation == 'add':
                result = num1 + num2
            elif operation == 'subtract':
                result = num1 - num2
            elif operation == 'multiply':
                result = num1 * num2
            elif operation == 'divide':
                if num2 == 0:
                    return Response({"error": "Cannot divide by zero."}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
            else:
                return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

            serializer.validated_data['result'] = result
            serializer.validated_data['operation'] = operation
            serializer.save(result=result, operation=operation)

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ClearAPIView(APIView):
    def post(self, request):
        calculation = Calculation.objects.create(num1=0, num2=0, operation='clear', result=0)

        Calculation.objects.exclude(pk=calculation.pk).delete()

        return Response({"message": "Calculator cleared."}, status=status.HTTP_200_OK)
    
class ResultAPIView(APIView):
    def get(self, request):
        last_calculation = Calculation.objects.last()
        if last_calculation:
            return Response({"result": last_calculation.result}, status=status.HTTP_200_OK)
        else:
            return Response({"result": 0.0}, status=status.HTTP_200_OK)