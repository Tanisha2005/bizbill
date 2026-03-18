from django import forms
from core.models import Product, Customer, Category, Expense
from .models import Invoice, Payment


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = [
            'customer', 'supply_type', 'invoice_date',
            'due_date', 'discount_percent', 'notes', 'terms',
        ]
        widgets = {
            'invoice_date': forms.DateInput(attrs={
                'type': 'date', 'class': 'form-control'
            }),
            'due_date': forms.DateInput(attrs={
                'type': 'date', 'class': 'form-control'
            }),
            'notes': forms.Textarea(attrs={
                'rows': 2, 'class': 'form-control'
            }),
            'terms': forms.Textarea(attrs={
                'rows': 2, 'class': 'form-control'
            }),
            'customer': forms.Select(attrs={
                'class': 'form-select'
            }),
            'supply_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'discount_percent': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, business=None, **kwargs):
        super().__init__(*args, **kwargs)
        if business:
            self.fields['customer'].queryset = Customer.objects.filter(
                business=business, is_active=True
            )


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_date', 'method', 'reference', 'notes']
        widgets = {
            'payment_date': forms.DateInput(attrs={
                'type': 'date', 'class': 'form-control'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'method': forms.Select(attrs={
                'class': 'form-select'
            }),
            'reference': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'notes': forms.Textarea(attrs={
                'rows': 2, 'class': 'form-control'
            }),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'sku', 'category', 'description', 'unit',
            'selling_price', 'cost_price', 'gst_rate',
            'hsn_code', 'stock_quantity', 'low_stock_alert', 'is_active',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'sku': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'rows': 3, 'class': 'form-control'
            }),
            'unit': forms.Select(attrs={'class': 'form-select'}),
            'selling_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'cost_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'gst_rate': forms.Select(attrs={'class': 'form-select'}),
            'hsn_code': forms.TextInput(attrs={'class': 'form-control'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'low_stock_alert': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'gst_rate': '5% for basic general store | 18% for stationery | 24% for special goods',
        }


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'name', 'customer_type', 'phone', 'email',
            'address', 'city', 'state', 'gstin',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_type': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={
                'rows': 2, 'class': 'form-control'
            }),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'gstin': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'category', 'amount', 'date', 'notes', 'receipt']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={
                'type': 'date', 'class': 'form-control'
            }),
            'notes': forms.Textarea(attrs={
                'rows': 2, 'class': 'form-control'
            }),
        }