# from django.urls import path
# from . import views
# urlpatterns = [
#     # Invoices
#     path('invoices/', views.invoice_list, name='invoice_list'),
#     path('invoices/new/', views.invoice_create, name='invoice_create'),
#     path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),
#     path('invoices/<int:pk>/pay/', views.invoice_pay, name='invoice_pay'),
#     path('invoices/<int:pk>/pdf/', views.invoice_pdf, name='invoice_pdf'),
#     path('invoices/<int:pk>/delete/', views.invoice_delete, name='invoice_delete'),
#
#     # Products
#     path('products/', views.product_list, name='product_list'),
#     path('products/new/', views.product_create, name='product_create'),
#     path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
#
#
#     # Customers
#     path('customers/', views.customer_list, name='customer_list'),
#     path('customers/new/', views.customer_create, name='customer_create'),
#
#
#     # Expenses
#     path('expenses/', views.expense_list, name='expense_list'),
#     path('expenses/new/', views.expense_create, name='expense_create'),
#
#     # JSON API for invoice builder
#     path('api/product/<int:pk>/', views.api_product_detail, name='api_product'),
#
# ]


# from django.urls import path
# from . import views
#
# urlpatterns = [
#     path('invoices/',     views.invoice_list,  name='invoice_list'),
#     path('products/',     views.product_list,  name='product_list'),
#     path('customers/',    views.customer_list, name='customer_list'),
#     path('expenses/',     views.expense_list,  name='expense_list'),
# ]


from django.urls import path
from . import views

urlpatterns = [
    # Invoices
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/new/', views.invoice_create, name='invoice_create'),
    path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('invoices/<int:pk>/pay/', views.invoice_pay, name='invoice_pay'),
    path('invoices/<int:pk>/pdf/', views.invoice_pdf, name='invoice_pdf'),
    path('invoices/<int:pk>/delete/', views.invoice_delete, name='invoice_delete'),
    # Products
    path('products/', views.product_list, name='product_list'),
    path('products/new/', views.product_create, name='product_create'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/new/', views.customer_create, name='customer_create'),
    # Expenses
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/new/', views.expense_create, name='expense_create'),
    # API
    path('api/product/<int:pk>/', views.api_product_detail, name='api_product'),
    # Small Payments
    path('cash/', views.cash_entry_list, name='cash_entry_list'),
    path('cash/new/', views.cash_entry_create, name='cash_entry_create'),

]
