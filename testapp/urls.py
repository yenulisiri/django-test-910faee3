from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.CalculationAPIView.as_view(), kwargs={'operation': 'add'}, name='add'),
    path('subtract/', views.CalculationAPIView.as_view(), kwargs={'operation': 'subtract'}, name='subtract'),
    path('multiply/', views.CalculationAPIView.as_view(), kwargs={'operation': 'multiply'}, name='multiply'),
    path('divide/', views.CalculationAPIView.as_view(), kwargs={'operation': 'divide'}, name='divide'),
    path('clear/', views.ClearAPIView.as_view(), name='clear'),
    path('result/', views.ResultAPIView.as_view(), name='result'),
]