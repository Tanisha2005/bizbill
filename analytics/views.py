
from datetime import date, timedelta
import json

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, F
from django.utils import timezone

from core.models import (
    BusinessProfile,
    Customer,
    Product,
    Expense,
    CashEntry,
)

from billing.models import Invoice, InvoiceItem


# =============================================================
# COMMON HELPERS
# =============================================================

def get_business(request):
    return get_object_or_404(
        BusinessProfile,
        user=request.user
    )


def get_issued_invoices(business):
    """
    Invoices that count as issued sales.

    Draft and cancelled invoices are excluded.
    """
    return Invoice.objects.filter(
        business=business,
        status__in=[
            'sent',
            'paid',
            'partial',
            'overdue',
        ]
    )


def get_month_start(year, month):
    return date(year, month, 1)


def get_next_month_start(year, month):
    if month == 12:
        return date(year + 1, 1, 1)

    return date(year, month + 1, 1)


def get_month_with_offset(today, offset):
    """
    Returns the first day of a month offset from today.
    offset=0 means current month.
    offset=-1 means previous month.
    """
    month_index = today.year * 12 + today.month - 1 + offset

    year = month_index // 12
    month = month_index % 12 + 1

    return date(year, month, 1)


# =============================================================
# DASHBOARD
# =============================================================

@login_required
def dashboard(request):

    business = get_business(request)
    today = timezone.localdate()

    invoices = Invoice.objects.filter(
        business=business
    )

    sales_invoices = get_issued_invoices(business)

    cash_entries = CashEntry.objects.filter(
        business=business
    )

    expenses = Expense.objects.filter(
        business=business
    )

    # ---------------------------------------------------------
    # SELECTED MONTH
    # ---------------------------------------------------------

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

    except (ValueError, TypeError):
        selected_month = today.month
        selected_year = today.year

    month_start = get_month_start(
        selected_year,
        selected_month
    )

    month_end = get_next_month_start(
        selected_year,
        selected_month
    )

    selected_month_label = month_start.strftime('%B %Y')

    # ---------------------------------------------------------
    # MONTHLY FINANCIAL SUMMARY
    # ---------------------------------------------------------

    cash_sales = cash_entries.filter(
        date__gte=month_start,
        date__lt=month_end
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    invoice_sales = sales_invoices.filter(
        invoice_date__gte=month_start,
        invoice_date__lt=month_end
    ).aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    recorded_expenses = expenses.filter(
        date__gte=month_start,
        date__lt=month_end
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_sales = cash_sales + invoice_sales

    estimated_surplus = total_sales - recorded_expenses

    financial_summary = {
        'cash_sales': cash_sales,
        'invoice_sales': invoice_sales,
        'total_sales': total_sales,
        'expenses': recorded_expenses,
        'surplus': estimated_surplus,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'month_label': selected_month_label,
    }

    # ---------------------------------------------------------
    # KPI CARDS
    # ---------------------------------------------------------

    current_month_start = today.replace(day=1)

    last_month_end = current_month_start - timedelta(days=1)

    last_month_start = last_month_end.replace(day=1)

    year_start = today.replace(
        month=1,
        day=1
    )

    today_revenue = sales_invoices.filter(
        invoice_date=today
    ).aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    month_revenue = sales_invoices.filter(
        invoice_date__gte=current_month_start,
        invoice_date__lte=today
    ).aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    last_month_revenue = sales_invoices.filter(
        invoice_date__gte=last_month_start,
        invoice_date__lte=last_month_end
    ).aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    year_revenue = sales_invoices.filter(
        invoice_date__gte=year_start,
        invoice_date__lte=today
    ).aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    outstanding = invoices.filter(
        status__in=[
            'draft',
            'sent',
            'partial',
            'overdue',
        ]
    ).aggregate(
        total=Sum('amount_due')
    )['total'] or 0

    overdue_count = invoices.filter(
        status='overdue'
    ).count()

    low_stock_count = Product.objects.filter(
        business=business,
        stock_quantity__lte=F('low_stock_alert')
    ).count()

    if last_month_revenue > 0:
        mom_change = round(
            (
                (month_revenue - last_month_revenue)
                / last_month_revenue
            ) * 100,
            1
        )
    else:
        mom_change = 0

    kpis = {
        'today_revenue': today_revenue,
        'month_revenue': month_revenue,
        'year_revenue': year_revenue,
        'outstanding': outstanding,
        'overdue_count': overdue_count,
        'low_stock_count': low_stock_count,
        'mom_change': mom_change,
    }

    # ---------------------------------------------------------
    # REVENUE VS EXPENSES - LAST 6 CALENDAR MONTHS
    # ---------------------------------------------------------

    months_data = []

    for i in range(5, -1, -1):

        m_start = get_month_with_offset(
            today,
            -i
        )

        m_end = get_next_month_start(
            m_start.year,
            m_start.month
        )

        invoice_total = sales_invoices.filter(
            invoice_date__gte=m_start,
            invoice_date__lt=m_end
        ).aggregate(
            total=Sum('grand_total')
        )['total'] or 0

        cash_total = cash_entries.filter(
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        expense_total = expenses.filter(
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        revenue_total = invoice_total + cash_total

        months_data.append({
            'month': m_start.strftime('%b %Y'),
            'revenue': float(revenue_total),
            'expense': float(expense_total),
            'profit': float(revenue_total - expense_total),
        })

    # ---------------------------------------------------------
    # INVOICE STATUS DISTRIBUTION
    # ---------------------------------------------------------

    status_dist = list(
        invoices.values(
            'status'
        ).annotate(
            count=Count('id'),
            total=Sum('grand_total')
        )
    )

    # ---------------------------------------------------------
    # TOP PRODUCTS BY REVENUE
    # ---------------------------------------------------------

    top_products = list(
        InvoiceItem.objects.filter(
            invoice__business=business,
            invoice__status__in=[
                'sent',
                'paid',
                'partial',
                'overdue',
            ]
        ).values(
            'product__name'
        ).annotate(
            total_revenue=Sum('line_total'),
            total_qty=Sum('quantity')
        ).order_by(
            '-total_revenue'
        )[:5]
    )

    top_products_data = [
        {
            'name': p['product__name'] or 'Unknown Product',
            'revenue': float(p['total_revenue']),
            'qty': float(p['total_qty']),
        }
        for p in top_products
    ]

    # ---------------------------------------------------------
    # RECENT INVOICES
    # ---------------------------------------------------------

    recent_invoices = invoices.select_related(
        'customer'
    ).order_by(
        '-created_at'
    )[:8]

    # ---------------------------------------------------------
    # MONTH AND YEAR SELECTOR
    # ---------------------------------------------------------

    month_choices = [
        (1, 'January'),
        (2, 'February'),
        (3, 'March'),
        (4, 'April'),
        (5, 'May'),
        (6, 'June'),
        (7, 'July'),
        (8, 'August'),
        (9, 'September'),
        (10, 'October'),
        (11, 'November'),
        (12, 'December'),
    ]

    year_choices = range(
        today.year - 5,
        today.year + 1
    )

    # ---------------------------------------------------------
    # DASHBOARD CONTEXT
    # ---------------------------------------------------------

    context = {
        'kpis': kpis,

        'financial_summary': financial_summary,

        'recent_invoices': recent_invoices,

        'months_data_json': json.dumps(
            months_data
        ),

        'status_dist_json': json.dumps(
            status_dist,
            default=str
        ),

        'top_products_json': json.dumps(
            top_products_data
        ),

        'month_choices': month_choices,

        'year_choices': year_choices,

        'today': today,
    }

    return render(
        request,
        'analytics/dashboard.html',
        context
    )


# =============================================================
# REVENUE REPORT
# =============================================================

@login_required
def revenue_report(request):

    business = get_business(request)

    period = request.GET.get(
        'period',
        'monthly'
    )

    today = timezone.localdate()

    invoices = get_issued_invoices(business)

    data = []

    # ---------------------------------------------------------
    # DAILY - LAST 30 DAYS
    # ---------------------------------------------------------

    if period == 'daily':

        for i in range(29, -1, -1):

            current_date = today - timedelta(days=i)

            revenue = invoices.filter(
                invoice_date=current_date
            ).aggregate(
                total=Sum('grand_total')
            )['total'] or 0

            expense = Expense.objects.filter(
                business=business,
                date=current_date
            ).aggregate(
                total=Sum('amount')
            )['total'] or 0

            data.append({
                'label': current_date.strftime('%d %b'),
                'revenue': float(revenue),
                'expense': float(expense),
            })

    # ---------------------------------------------------------
    # WEEKLY - LAST 12 WEEKS
    # ---------------------------------------------------------

    elif period == 'weekly':

        for i in range(11, -1, -1):

            week_end = today - timedelta(days=i * 7)

            week_start = week_end - timedelta(days=6)

            revenue = invoices.filter(
                invoice_date__gte=week_start,
                invoice_date__lte=week_end
            ).aggregate(
                total=Sum('grand_total')
            )['total'] or 0

            expense = Expense.objects.filter(
                business=business,
                date__gte=week_start,
                date__lte=week_end
            ).aggregate(
                total=Sum('amount')
            )['total'] or 0

            data.append({
                'label': week_start.strftime('%d %b'),
                'revenue': float(revenue),
                'expense': float(expense),
            })

    # ---------------------------------------------------------
    # MONTHLY - LAST 12 MONTHS
    # ---------------------------------------------------------

    elif period == 'monthly':

        for i in range(11, -1, -1):

            m_start = get_month_with_offset(
                today,
                -i
            )

            m_end = get_next_month_start(
                m_start.year,
                m_start.month
            )

            revenue = invoices.filter(
                invoice_date__gte=m_start,
                invoice_date__lt=m_end
            ).aggregate(
                total=Sum('grand_total')
            )['total'] or 0

            expense = Expense.objects.filter(
                business=business,
                date__gte=m_start,
                date__lt=m_end
            ).aggregate(
                total=Sum('amount')
            )['total'] or 0

            data.append({
                'label': m_start.strftime('%b %Y'),
                'revenue': float(revenue),
                'expense': float(expense),
            })

    # ---------------------------------------------------------
    # YEARLY - LAST 5 YEARS
    # ---------------------------------------------------------

    else:

        for year in range(
            today.year - 4,
            today.year + 1
        ):

            revenue = invoices.filter(
                invoice_date__year=year
            ).aggregate(
                total=Sum('grand_total')
            )['total'] or 0

            expense = Expense.objects.filter(
                business=business,
                date__year=year
            ).aggregate(
                total=Sum('amount')
            )['total'] or 0

            data.append({
                'label': str(year),
                'revenue': float(revenue),
                'expense': float(expense),
            })

    # ---------------------------------------------------------
    # GST SUMMARY
    # ---------------------------------------------------------

    gst = invoices.aggregate(

        total_cgst=Sum('cgst_amount'),

        total_sgst=Sum('sgst_amount'),

        total_igst=Sum('igst_amount'),

    )

    # ---------------------------------------------------------
    # TOP CUSTOMERS
    # ---------------------------------------------------------

    top_customers = Customer.objects.filter(
        business=business
    ).annotate(
        total_billed=Sum(
            'invoices__grand_total'
        )
    ).order_by(
        '-total_billed'
    )[:5]

    # ---------------------------------------------------------
    # MONTHLY INVOICE TOTALS - LAST 12 MONTHS
    # ---------------------------------------------------------

    monthly_totals = []

    for i in range(11, -1, -1):

        m_start = get_month_with_offset(
            today,
            -i
        )

        m_end = get_next_month_start(
            m_start.year,
            m_start.month
        )

        month_invoices = invoices.filter(
            invoice_date__gte=m_start,
            invoice_date__lt=m_end
        )

        total = month_invoices.aggregate(
            total=Sum('grand_total')
        )['total'] or 0

        count = month_invoices.count()

        monthly_totals.append({
            'month': m_start.strftime('%B %Y'),
            'count': count,
            'total': total,
        })

    # ---------------------------------------------------------
    # TOTAL FOR 12 MONTHS
    # ---------------------------------------------------------

    total_12_months = sum(
        (m['total'] for m in monthly_totals),
        0
    )

    total_12_count = sum(
        m['count']
        for m in monthly_totals
    )

    # ---------------------------------------------------------
    # PERIOD CHOICES
    # ---------------------------------------------------------

    period_choices = [
        ('daily', 'Daily (30 days)'),
        ('weekly', 'Weekly (12 weeks)'),
        ('monthly', 'Monthly (12 months)'),
        ('yearly', 'Yearly (5 years)'),
    ]

    # ---------------------------------------------------------
    # REVENUE REPORT CONTEXT
    # ---------------------------------------------------------

    context = {
        'period': period,

        'period_choices': period_choices,

        'chart_data_json': json.dumps(data),

        'gst': gst,

        'top_customers': top_customers,

        'monthly_totals': monthly_totals,

        'total_12_months': total_12_months,

        'total_12_count': total_12_count,
    }

    return render(
        request,
        'analytics/revenue_report.html',
        context
    )


# =============================================================
# EXPENSE ANALYTICS
# =============================================================

@login_required
def expense_analytics(request):

    business = get_business(request)

    today = timezone.localdate()

    year_start = today.replace(
        month=1,
        day=1
    )

    expenses = Expense.objects.filter(
        business=business,
        date__gte=year_start,
        date__lte=today
    )

    # ---------------------------------------------------------
    # EXPENSES BY CATEGORY
    # ---------------------------------------------------------

    by_category = list(
        expenses.values(
            'category'
        ).annotate(
            total=Sum('amount'),
            count=Count('id')
        ).order_by(
            '-total'
        )
    )

    # ---------------------------------------------------------
    # MONTHLY EXPENSES - LAST 12 MONTHS
    # ---------------------------------------------------------

    monthly = []

    for i in range(11, -1, -1):

        m_start = get_month_with_offset(
            today,
            -i
        )

        m_end = get_next_month_start(
            m_start.year,
            m_start.month
        )

        amount = Expense.objects.filter(
            business=business,
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        monthly.append({
            'month': m_start.strftime('%b %Y'),
            'amount': float(amount),
        })

    # ---------------------------------------------------------
    # TOTAL THIS YEAR
    # ---------------------------------------------------------

    total_this_year = expenses.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # ---------------------------------------------------------
    # EXPENSE ANALYTICS CONTEXT
    # ---------------------------------------------------------

    context = {
        'by_category_json': json.dumps(
            by_category,
            default=str
        ),

        'monthly_json': json.dumps(
            monthly
        ),

        'expenses': Expense.objects.filter(
            business=business
        ).order_by(
            '-date'
        )[:20],

        'total_this_year': total_this_year,
    }

    return render(
        request,
        'analytics/expense_analytics.html',
        context
    )
