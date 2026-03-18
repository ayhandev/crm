from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Sum
from django.contrib.auth.forms import UserCreationForm

from .models import Company, Customer
from .forms import CompanyForm, ContactHistoryForm, CustomerForm

# --- МИКСИНЫ ДЛЯ ОГРАНИЧЕНИЯ ДОСТУПА ---

class AgentAccessMixin(LoginRequiredMixin):
    """Миксин: Админы видят всё, Агенты — только свои записи"""
    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff or self.request.user.is_superuser:
            return qs
        return qs.filter(agent=self.request.user)

# --- ОБЩИЕ ПРЕДСТАВЛЕНИЯ ---

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'crm/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Фильтруем данные в зависимости от роли
        if user.is_staff or user.is_superuser:
            companies = Company.objects.all()
            customers = Customer.objects.all()
        else:
            companies = Company.objects.filter(agent=user)
            customers = Customer.objects.filter(agent=user)

        context['total_companies'] = companies.count()
        context['total_customers'] = customers.count()
        
        # Сумма всех бюджетов
        total_budget = customers.aggregate(Sum('budget'))['budget__sum'] or 0
        context['total_budget'] = total_budget

        # Последние записи
        context['recent_companies'] = companies.order_by('-created_at')[:5]
        context['recent_customers'] = customers.order_by('-created_at')[:5]
        
        return context


# --- БЛОК КОМПАНИЙ (ЮР. ЛИЦА) ---

class CompanyListView(AgentAccessMixin, ListView):
    model = Company
    template_name = 'crm/company_list.html'
    context_object_name = 'companies'

class CompanyDetailView(AgentAccessMixin, DetailView):
    model = Company
    template_name = 'crm/company_detail.html'
    context_object_name = 'company'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['history_form'] = ContactHistoryForm() # Добавляем форму в контекст
        return context

class CompanyCreateView(LoginRequiredMixin, CreateView):
    model = Company
    form_class = CompanyForm
    template_name = 'crm/company_form.html'
    success_url = reverse_lazy('crm:company_list')

    def form_valid(self, form):
        form.instance.agent = self.request.user  # Привязываем агента автоматически
        return super().form_valid(form)

class CompanyUpdateView(AgentAccessMixin, UpdateView):
    model = Company
    form_class = CompanyForm
    template_name = 'crm/company_form.html'
    
    def get_success_url(self):
        return reverse_lazy('crm:company_detail', kwargs={'pk': self.object.pk})

# --- БЛОК ЗАКАЗЧИКОВ (ФИЗ. ЛИЦА) ---

class CustomerListView(AgentAccessMixin, ListView):
    model = Customer
    template_name = 'crm/customer_list.html'
    context_object_name = 'customers'

class CustomerDetailView(AgentAccessMixin, DetailView):
    model = Customer
    template_name = 'crm/customer_detail.html'
    context_object_name = 'customer'

class CustomerCreateView(LoginRequiredMixin, CreateView):
    model = Customer
    form_class = CustomerForm
    template_name = 'crm/customer_form.html'
    success_url = reverse_lazy('crm:customer_list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Агент видит в выпадающем списке только ТЕ компании, которые он сам зарегистрировал
        if not self.request.user.is_staff and not self.request.user.is_superuser:
            form.fields['company'].queryset = Company.objects.filter(agent=self.request.user)
        return form

    def form_valid(self, form):
        form.instance.agent = self.request.user # Привязываем агента автоматически
        return super().form_valid(form)

class CustomerUpdateView(AgentAccessMixin, UpdateView):
    model = Customer
    form_class = CustomerForm
    template_name = 'crm/customer_form.html'
    
    def get_success_url(self):
        return reverse_lazy('crm:customer_detail', kwargs={'pk': self.object.pk})

# --- ИНТЕРАКТИВНЫЕ ОБНОВЛЕНИЯ (AJAX/POST) ---

@login_required
@require_POST
def update_customer_status(request, pk):
    # Используем фильтр по агенту прямо в get_object_or_404 для безопасности
    if request.user.is_staff:
        customer = get_object_or_404(Customer, pk=pk)
    else:
        customer = get_object_or_404(Customer, pk=pk, agent=request.user)
    
    new_status = request.POST.get('status')
    if new_status in dict(Customer.STATUS_CHOICES):
        customer.status = new_status
        customer.save()
    return redirect('crm:customer_detail', pk=pk)

@login_required
@require_POST
def toggle_customer_stage(request, pk, stage_field):
    customer = get_object_or_404(Customer, pk=pk)
    # Проверка доступа
    if customer.agent == request.user or request.user.is_staff:
        allowed_stages = ['step_foundation', 'step_walls_1', 'step_walls_2', 'step_roof']
        if stage_field in allowed_stages:
            current_value = getattr(customer, stage_field)
            setattr(customer, stage_field, not current_value)
            customer.save()
    return redirect('crm:customer_detail', pk=pk)

@login_required
@require_POST
def add_contact_history(request, pk):
    # Аналогично: агент может добавить историю только СВОЕЙ компании
    if request.user.is_staff:
        company = get_object_or_404(Company, pk=pk)
    else:
        company = get_object_or_404(Company, pk=pk, agent=request.user)

    form = ContactHistoryForm(request.POST)
    if form.is_valid():
        history = form.save(commit=False)
        history.company = company
        history.save()
    return redirect('crm:company_detail', pk=pk)