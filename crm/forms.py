from django import forms
from .models import Company, CompanyContactHistory, Customer

TAILWIND_INPUT_CLASSES = (
    "w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "transition duration-200 text-gray-700 bg-white"
)

TAILWIND_FILE_CLASSES = (
    "w-full text-sm text-gray-500 "
    "file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 "
    "file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 "
    "hover:file:bg-blue-100 transition duration-200 cursor-pointer"
)

class TailwindMixin:
    def apply_tailwind(self):
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.FileInput, forms.ClearableFileInput)):
                field.widget.attrs.update({'class': TAILWIND_FILE_CLASSES})
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({
                    'class': "w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 focus:ring-2 cursor-pointer"
                })
            else:
                field.widget.attrs.update({'class': TAILWIND_INPUT_CLASSES})
                
                # Добавляем тип date для календаря
                if isinstance(field.widget, forms.DateInput):
                    field.widget.attrs['type'] = 'date'
                
                if not field.widget.attrs.get('placeholder'):
                    field.widget.attrs['placeholder'] = field.label or field_name


class CompanyForm(forms.ModelForm, TailwindMixin):
    class Meta:
        model = Company
        fields = [
            'name', 'inn', 'legal_address', 'contact_person', 
            'phone', 'email', 'document_scan', 'notes'
        ]
        widgets = {
            'legal_address': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 4}),
            # Заменяем ClearableFileInput на обычный FileInput
            'document_scan': forms.FileInput(), 
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_tailwind()


class CustomerForm(forms.ModelForm, TailwindMixin):
    class Meta:
        model = Customer
        fields = [
            'first_name', 'last_name', 'phone', 'company', 
            'object_address', 'status', 'budget', 
            'step_foundation', 'step_walls_1', 'step_walls_2', 'step_roof',
            'deadline_date', 'plans', 'estimates', 'other_docs', 'internal_notes'
        ]
        widgets = {
            'object_address': forms.Textarea(attrs={'rows': 2}),
            'internal_notes': forms.Textarea(attrs={'rows': 4}),
            'deadline_date': forms.DateInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_tailwind()
        
        self.fields['company'].empty_label = "Выберите строителя..."
        self.fields['company'].widget.attrs.update({
            'class': TAILWIND_INPUT_CLASSES + " cursor-pointer"
        })



class ContactHistoryForm(forms.ModelForm):
    class Meta:
        model = CompanyContactHistory
        fields = ['contact_date', 'summary']
        widgets = {
            'contact_date': forms.DateInput(attrs={'type': 'date', 'class': 'w-full px-3 py-2 border rounded-xl shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm'}),
            'summary': forms.Textarea(attrs={'rows': 3, 'class': 'w-full px-3 py-2 border rounded-xl shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm', 'placeholder': 'О чем договорились?'}),
        }