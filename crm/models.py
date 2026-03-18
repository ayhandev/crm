from django.db import models
from django.contrib.auth.models import User

def company_directory_path(instance, filename):
    return f'companies/agent_{instance.agent.id}/{instance.inn}/{filename}'

def customer_directory_path(instance, filename):
    return f'customers/agent_{instance.agent.id}/{instance.company.inn}/{filename}'

class Company(models.Model):
    agent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='companies', verbose_name="Агент")
    name = models.CharField("Название компании", max_length=255)
    inn = models.CharField("ИНН", max_length=20, unique=True)
    legal_address = models.TextField("Юридический адрес")
    
    contact_person = models.CharField("Контактное лицо", max_length=255)
    phone = models.CharField("Телефон", max_length=20)
    email = models.EmailField("Email", blank=True, null=True)
    
    document_scan = models.FileField("Скан документов", upload_to=company_directory_path, blank=True, null=True)
    notes = models.TextField("Общие примечания", blank=True)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Компания (Строитель)"
        verbose_name_plural = "Компании (Строители)"
        ordering = ['-created_at']

    def __str__(self):
        return self.name

class CompanyContactHistory(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='contact_history')
    contact_date = models.DateField("Дата контакта")
    summary = models.TextField("О чем был разговор")
    
    class Meta:
        verbose_name = "История контакта"
        verbose_name_plural = "Истории контактов"
        ordering = ['-contact_date']

class Customer(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('work', 'В работе'),
        ('completed', 'Завершен'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='customers', verbose_name="Компания (Строитель)")
    agent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='customers', verbose_name="Агент")
    
    first_name = models.CharField("Имя заказчика", max_length=100)
    last_name = models.CharField("Фамилия заказчика", max_length=100)
    phone = models.CharField("Телефон", max_length=20)
    object_address = models.TextField("Адрес объекта")
    
    # Новые поля по скринам
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default='new')
    budget = models.DecimalField("Сумма строительства", max_digits=12, decimal_places=2, default=0)
    
    step_foundation = models.BooleanField("Фундамент", default=False)
    step_walls_1 = models.BooleanField("Стены 1-й этаж", default=False)
    step_walls_2 = models.BooleanField("Стены 2-й этаж", default=False)
    step_roof = models.BooleanField("Крыша", default=False)
    
    deadline_date = models.DateField("Срок до", blank=True, null=True)

    # Документы
    plans = models.FileField("Планы", upload_to=customer_directory_path, blank=True, null=True)
    estimates = models.FileField("Сметы", upload_to=customer_directory_path, blank=True, null=True)
    other_docs = models.FileField("Прочие документы", upload_to=customer_directory_path, blank=True, null=True)
    
    internal_notes = models.TextField("Заметки для себя", blank=True)
    created_at = models.DateTimeField("Дата регистрации", auto_now_add=True)

    class Meta:
        verbose_name = "Заказ (Договор)"
        verbose_name_plural = "Заказы (Договора)"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.company.name})"