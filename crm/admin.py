from django.contrib import admin
from .models import Company, Customer, CompanyContactHistory

class CompanyContactHistoryInline(admin.TabularInline):
    model = CompanyContactHistory
    extra = 1

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'inn', 'agent', 'created_at')
    list_filter = ('agent', 'created_at')
    search_fields = ('name', 'inn', 'contact_person')
    inlines = [CompanyContactHistoryInline]

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'company', 'agent', 'created_at')
    list_filter = ('agent', 'company')
    search_fields = ('last_name', 'phone', 'object_address')