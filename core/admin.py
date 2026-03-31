# Admin registration makes your models visible in the Django admin panel at /admin/:


from django.contrib import admin
from .models import BusinessProfile, Customer, Product, Category, Expense
from .models import BusinessProfile, Category, Product, Customer, Expense, CashEntry

@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'gstin', 'phone', 'city']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'sku', 'category', 'selling_price', 'gst_rate', 'stock_quantity', 'is_active']
    list_filter = ['category', 'gst_rate', 'is_active']
    search_fields = ['name', 'sku', 'hsn_code']

    # This makes GST rate editable right from the list view
    list_editable = ['gst_rate', 'selling_price']

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'customer_type', 'phone', 'city']
    list_filter = ['customer_type', 'is_active']
    search_fields = ['name', 'phone', 'gstin']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'amount', 'date']
    list_filter = ['category']
    date_hierarchy = 'date'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(CashEntry)
class CashEntryAdmin(admin.ModelAdmin):
    list_display = ['date', 'description', 'amount', 'payment_method', 'business']
    list_filter  = ['payment_method', 'date']
    search_fields = ['description']
