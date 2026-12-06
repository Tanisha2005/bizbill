
from datetime import timedelta
import calendar
import json
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.db.models import Sum
from django.utils import timezone

from core.models import (
    BusinessProfile,
    Product,
    Customer,
    Expense,
    CashEntry,
)

from .models import Invoice, InvoiceItem, Payment
from .forms import (
    InvoiceForm,
    PaymentForm,
    ProductForm,
    CustomerForm,
    ExpenseForm,
)


def get_business(request):
    return get_object_or_404(
        BusinessProfile,
        user=request.user
    )



@login_required
def invoice_list(request):
    business = get_business(request)
    today = timezone.localdate()

    period = request.GET.get('period', 'all')

    invoices = Invoice.objects.filter(
        business=business
    ).select_related('customer')

    selected_month = today.month
    selected_year = today.year

    if period == 'daily':
        invoices = invoices.filter(
            invoice_date=today
        )
        label = 'Today'

    elif period == 'weekly':
        week_start = today - timedelta(days=today.weekday())

        invoices = invoices.filter(
            invoice_date__gte=week_start,
            invoice_date__lte=today
        )
        label = 'This Week'

    elif period == 'monthly':
        invoices = invoices.filter(
            invoice_date__year=today.year,
            invoice_date__month=today.month
        )
        label = 'This Month'

    elif period == 'custom':
        try:
            selected_month = int(
                request.GET.get('month', today.month)
            )

            selected_year = int(
                request.GET.get('year', today.year)
            )

            if not 1 <= selected_month <= 12:
                raise ValueError

            if not 2000 <= selected_year <= today.year:
                raise ValueError

        except (TypeError, ValueError):
            selected_month = today.month
            selected_year = today.year

            messages.warning(
                request,
                "Invalid month or year. Showing the current month."
            )

        invoices = invoices.filter(
            invoice_date__year=selected_year,
            invoice_date__month=selected_month
        )

        label = (
            f"{calendar.month_name[selected_month]} "
            f"{selected_year}"
        )

    else:
        period = 'all'
        label = 'All Time'

    period_choices = [
        ('daily', 'Today'),
        ('weekly', 'This Week'),
        ('monthly', 'This Month'),
        ('all', 'All Time'),
    ]

    month_choices = [
        (month_num, calendar.month_name[month_num])
        for month_num in range(1, 13)
    ]

    year_choices = list(
        range(2000, today.year + 1)
    )

    invoices = invoices.order_by(
        '-invoice_date',
        '-id'
    )

    return render(request, 'billing/invoice_list.html', {
        'invoices': invoices,
        'period': period,
        'label': label,
        'period_choices': period_choices,
        'month_choices': month_choices,
        'year_choices': year_choices,
        'selected_month': selected_month,
        'selected_year': selected_year,
    })



@login_required
def invoice_create(request):
    business = get_business(request)

    if request.method == 'POST':
        form = InvoiceForm(request.POST, business=business)

        if form.is_valid():
            with transaction.atomic():
                invoice = form.save(commit=False)
                invoice.business = business
                invoice.status = 'draft'

                if not invoice.invoice_number:
                    invoice.invoice_number = invoice.generate_invoice_number()

                invoice.save()

                items_data = json.loads(
                    request.POST.get('items_json', '[]')
                )

                for item in items_data:
                    product = get_object_or_404(
                        Product,
                        pk=item['product_id'],
                        business=business
                    )

                    quantity = Decimal(str(item['quantity']))

                    InvoiceItem.objects.create(
                        invoice=invoice,
                        product=product,
                        description=item.get(
                            'description',
                            product.name
                        ),
                        quantity=quantity,
                        unit_price=Decimal(str(item['unit_price'])),
                    )

                    product.stock_quantity -= quantity
                    product.save()

                invoice.calculate_totals()

                messages.success(
                    request,
                    f"Invoice {invoice.invoice_number} created!"
                )

                return redirect('invoice_detail', pk=invoice.pk)

        else:
            print("INVOICE ERRORS:", form.errors)
            messages.error(request, "Please fix the errors below.")

    else:
        form = InvoiceForm(business=business)

    products = Product.objects.filter(
        business=business,
        is_active=True
    ).values(
        'id',
        'name',
        'selling_price',
        'gst_rate',
        'unit',
        'stock_quantity'
    )

    return render(request, 'billing/invoice_form.html', {
        'form': form,
        'products_json': json.dumps(list(products), default=str),
        'customers': Customer.objects.filter(
            business=business,
            is_active=True
        ),
    })


@login_required
def invoice_detail(request, pk):
    business = get_business(request)

    invoice = get_object_or_404(
        Invoice,
        pk=pk,
        business=business
    )

    payment_form = PaymentForm()

    return render(request, 'billing/invoice_detail.html', {
        'invoice': invoice,
        'payments': invoice.payments.all(),
        'payment_form': payment_form,
    })


@login_required
def invoice_pay(request, pk):
    business = get_business(request)

    invoice = get_object_or_404(
        Invoice,
        pk=pk,
        business=business
    )

    if request.method == 'POST':
        form = PaymentForm(request.POST)

        if form.is_valid():
            payment = form.save(commit=False)
            payment.invoice = invoice
            payment.save()

            messages.success(
                request,
                f"Payment of ₹{payment.amount} recorded!"
            )

    return redirect('invoice_detail', pk=pk)


@login_required
def invoice_pdf(request, pk):
    from .pdf_generator import generate_invoice_pdf

    business = get_business(request)

    invoice = get_object_or_404(
        Invoice,
        pk=pk,
        business=business
    )

    buffer = generate_invoice_pdf(invoice)

    response = HttpResponse(
        buffer,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="Invoice-{invoice.invoice_number}.pdf"'
    )

    return response


@login_required
def invoice_delete(request, pk):
    business = get_business(request)

    invoice = get_object_or_404(
        Invoice,
        pk=pk,
        business=business
    )

    if request.method == 'POST':
        num = invoice.invoice_number
        invoice.delete()

        messages.success(
            request,
            f"Invoice {num} deleted."
        )

        return redirect('invoice_list')

    return render(request, 'billing/invoice_confirm_delete.html', {
        'invoice': invoice
    })


@login_required
def product_list(request):
    business = get_business(request)

    products = Product.objects.filter(
        business=business
    ).select_related('category')

    return render(request, 'billing/product_list.html', {
        'products': products
    })


@login_required
def product_create(request):
    business = get_business(request)

    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save(commit=False)
            product.business = business
            product.save()

            messages.success(
                request,
                f"Product '{product.name}' added!"
            )

            return redirect('product_list')

        else:
            print("PRODUCT ERRORS:", form.errors)

    else:
        form = ProductForm()

    return render(request, 'billing/product_form.html', {
        'form': form,
        'action': 'Add'
    })


@login_required
def product_edit(request, pk):
    business = get_business(request)

    product = get_object_or_404(
        Product,
        pk=pk,
        business=business
    )

    if request.method == 'POST':
        form = ProductForm(
            request.POST,
            instance=product
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Product updated!"
            )

            return redirect('product_list')

        else:
            print("PRODUCT EDIT ERRORS:", form.errors)

    else:
        form = ProductForm(instance=product)

    return render(request, 'billing/product_form.html', {
        'form': form,
        'action': 'Edit'
    })


@login_required
def customer_list(request):
    business = get_business(request)

    customers = Customer.objects.filter(
        business=business
    )

    return render(request, 'billing/customer_list.html', {
        'customers': customers
    })


@login_required
def customer_create(request):
    business = get_business(request)

    if request.method == 'POST':
        form = CustomerForm(request.POST)

        if form.is_valid():
            customer = form.save(commit=False)
            customer.business = business
            customer.save()

            messages.success(
                request,
                f"Customer '{customer.name}' added!"
            )

            return redirect('customer_list')

        else:
            print("CUSTOMER ERRORS:", form.errors)

    else:
        form = CustomerForm()

    return render(request, 'billing/customer_form.html', {
        'form': form,
        'action': 'Add'
    })



@login_required
def expense_list(request):
    business = get_business(request)
    today = timezone.localdate()

    period = request.GET.get('period', 'monthly')

    expenses = Expense.objects.filter(
        business=business
    )

    selected_month = today.month
    selected_year = today.year

    if period == 'daily':
        expenses = expenses.filter(date=today)
        label = 'Today'

    elif period == 'weekly':
        week_start = today - timedelta(days=today.weekday())

        expenses = expenses.filter(
            date__gte=week_start,
            date__lte=today
        )

        label = 'This Week'

    elif period == 'monthly':
        expenses = expenses.filter(
            date__year=today.year,
            date__month=today.month
        )

        label = 'This Month'

    elif period == 'yearly':
        expenses = expenses.filter(
            date__year=today.year
        )

        label = 'This Year'

    elif period == 'custom':
        try:
            selected_month = int(
                request.GET.get('month', today.month)
            )

            selected_year = int(
                request.GET.get('year', today.year)
            )

            if not 1 <= selected_month <= 12:
                raise ValueError

            if not 2000 <= selected_year <= today.year:
                raise ValueError

        except (TypeError, ValueError):
            selected_month = today.month
            selected_year = today.year

            messages.warning(
                request,
                "Invalid month or year. Showing the current month."
            )

        expenses = expenses.filter(
            date__year=selected_year,
            date__month=selected_month
        )

        label = (
            f"{calendar.month_name[selected_month]} "
            f"{selected_year}"
        )

    else:
        period = 'all'
        label = 'All Time'

    total = expenses.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    by_category = expenses.values(
        'category'
    ).annotate(
        total=Sum('amount')
    ).order_by('-total')

    period_choices = [
        ('daily', 'Today'),
        ('weekly', 'This Week'),
        ('monthly', 'This Month'),
        ('yearly', 'This Year'),
        ('all', 'All Time'),
    ]

    month_choices = [
        (month_num, calendar.month_name[month_num])
        for month_num in range(1, 13)
    ]

    year_choices = list(
        range(2000, today.year + 1)
    )

    expenses = expenses.order_by('-date', '-id')

    return render(request, 'billing/expense_list.html', {
        'expenses': expenses,
        'total': total,
        'period': period,
        'label': label,
        'by_category': by_category,
        'period_choices': period_choices,
        'month_choices': month_choices,
        'year_choices': year_choices,
        'selected_month': selected_month,
        'selected_year': selected_year,
    })



@login_required
def expense_create(request):
    business = get_business(request)

    if request.method == 'POST':
        form = ExpenseForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            expense = form.save(commit=False)
            expense.business = business
            expense.save()

            messages.success(
                request,
                "Expense recorded!"
            )

            return redirect('expense_list')

        else:
            print("EXPENSE ERRORS:", form.errors)

    else:
        form = ExpenseForm()

    return render(request, 'billing/expense_form.html', {
        'form': form
    })


@login_required
def api_product_detail(request, pk):
    business = get_business(request)

    product = get_object_or_404(
        Product,
        pk=pk,
        business=business
    )

    return JsonResponse({
        'id': product.id,
        'name': product.name,
        'price': str(product.selling_price),
        'gst_rate': product.gst_rate,
        'unit': product.unit,
        'stock': str(product.stock_quantity),
    })


@login_required
def cash_entry_list(request):
    business = get_business(request)
    today = timezone.localdate()

    period = request.GET.get('period', 'daily')

    entries = CashEntry.objects.filter(
        business=business
    )

    selected_month = today.month
    selected_year = today.year

    if period == 'daily':
        entries = entries.filter(date=today)
        label = 'Today'

    elif period == 'weekly':
        week_start = today - timedelta(days=today.weekday())

        entries = entries.filter(
            date__gte=week_start,
            date__lte=today
        )

        label = 'This Week'

    elif period == 'monthly':
        entries = entries.filter(
            date__year=today.year,
            date__month=today.month
        )

        label = 'This Month'

    elif period == 'custom':
        try:
            selected_month = int(
                request.GET.get('month', today.month)
            )

            selected_year = int(
                request.GET.get('year', today.year)
            )

            if not 1 <= selected_month <= 12:
                raise ValueError

            if not 2000 <= selected_year <= today.year:
                raise ValueError

        except (TypeError, ValueError):
            selected_month = today.month
            selected_year = today.year

            messages.warning(
                request,
                "Invalid month or year. Showing the current month."
            )

        entries = entries.filter(
            date__year=selected_year,
            date__month=selected_month
        )

        label = (
            f"{calendar.month_name[selected_month]} "
            f"{selected_year}"
        )

    else:
        period = 'all'
        label = 'All Time'

    total = entries.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    period_choices = [
        ('daily', 'Today'),
        ('weekly', 'This Week'),
        ('monthly', 'This Month'),
        ('all', 'All Time'),
    ]

    month_choices = [
        (month_num, calendar.month_name[month_num])
        for month_num in range(1, 13)
    ]

    year_choices = list(
        range(2000, today.year + 1)
    )

    entries = entries.order_by(
        '-date',
        '-created_at'
    )

    return render(request, 'billing/cash_entry_list.html', {
        'entries': entries,
        'total': total,
        'period': period,
        'label': label,
        'period_choices': period_choices,
        'month_choices': month_choices,
        'year_choices': year_choices,
        'selected_month': selected_month,
        'selected_year': selected_year,
    })


@login_required
def cash_entry_create(request):
    business = get_business(request)

    if request.method == 'POST':
        description = request.POST.get('description')
        amount = request.POST.get('amount')
        entry_date = request.POST.get('date')
        payment_method = request.POST.get(
            'payment_method',
            'cash'
        )
        notes = request.POST.get('notes', '')

        CashEntry.objects.create(
            business=business,
            description=description,
            amount=amount,
            date=entry_date,
            payment_method=payment_method,
            notes=notes,
        )

        messages.success(
            request,
            f"Cash entry of ₹{amount} recorded!"
        )

        return redirect('cash_entry_list')

    return render(request, 'billing/cash_entry_form.html', {
        'today': timezone.localdate().strftime('%Y-%m-%d')
    })
