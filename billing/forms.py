from django import forms
from crispy_forms.helper import FormHelper
from core.models import Product, Customer, Category, Expense
from .models import Invoice, Payment


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = [
            'customer', 'supply_type', 'invoice_date',
            'due_date', 'discount_percent', 'notes', 'terms', 'status',
        ]
        widgets = {
            'invoice_date': forms.DateInput(attrs={'type': 'date'}),
            'due_date':     forms.DateInput(attrs={'type': 'date'}),
            'notes':        forms.Textarea(attrs={'rows': 2}),
            'terms':        forms.Textarea(attrs={'rows': 2}),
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
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'sku', 'category', 'description', 'unit',
            'selling_price', 'cost_price', 'gst_rate',
            'hsn_code', 'stock_quantity', 'low_stock_alert', 'is_active',
        ]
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


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'category', 'amount', 'date', 'notes', 'receipt']
        widgets = {
            'date':  forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }