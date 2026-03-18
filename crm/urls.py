from django.urls import path
from . import views

app_name = 'crm'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='index'),
    # Компании
    path('companies/', views.CompanyListView.as_view(), name='company_list'),
    path('companies/add/', views.CompanyCreateView.as_view(), name='company_add'),
    path('companies/<int:pk>/', views.CompanyDetailView.as_view(), name='company_detail'),
    path('companies/<int:pk>/edit/', views.CompanyUpdateView.as_view(), name='company_edit'),
    path('company/<int:pk>/history/', views.add_contact_history, name='add_contact_history'),

    # Заказчики
    path('customers/', views.CustomerListView.as_view(), name='customer_list'),
    path('customers/add/', views.CustomerCreateView.as_view(), name='customer_add'),
    path('customers/<int:pk>/', views.CustomerDetailView.as_view(), name='customer_detail'),
    path('customers/<int:pk>/edit/', views.CustomerUpdateView.as_view(), name='customer_edit'),

    path('customers/<int:pk>/update-status/', views.update_customer_status, name='update_status'),

    path('customers/<int:pk>/toggle-stage/<str:stage_field>/', views.toggle_customer_stage, name='toggle_stage'),

    
]