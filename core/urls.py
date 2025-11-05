from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),
    path('calcular/', views.calcular_financiamento, name='calcular_financiamento'),
    path('exportar-csv/', views.exportar_csv, name='exportar_csv'),
    path('salvar-contrato/', views.salvar_contrato, name='salvar_contrato'),
    path('carregar-contrato/<str:numero_contrato>/', views.carregar_contrato, name='carregar_contrato'),
    path('listar-contratos/', views.listar_contratos, name='listar_contratos'),
]