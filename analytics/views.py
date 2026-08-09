
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, F
from django.utils import timezone
from datetime import timedelta
import json

from core.models import BusinessProfile, Customer, Product, Expense
from billing.models import Invoice, Payment


def get_business(request):
    return get_object_or_404(
        BusinessProfile,
        user=request.user
    )


@login_required
def dashboard(request):

    business = get_business(request)

    today = timezone.now().date()

    month_start = today.replace(day=1)
    year_start = today.replace(month=1, day=1)

    last_month_end = month_start - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)

    invoices = Invoice.objects.filter(
        business=business
    )


    # =========================================================
    # KPI CARDS
    # =========================================================

    today_revenue = invoices.filter(
        invoice_date=today
    ).aggregate(
        s=Sum('grand_total')
    )['s'] or 0


    month_revenue = invoices.filter(
        invoice_date__gte=month_start
    ).aggregate(
        s=Sum('grand_total')
    )['s'] or 0


    last_month_revenue = invoices.filter(
        invoice_date__gte=last_month_start,
        invoice_date__lte=last_month_end
    ).aggregate(
        s=Sum('grand_total')
    )['s'] or 0


    year_revenue = invoices.filter(
        invoice_date__gte=year_start
    ).aggregate(
        s=Sum('grand_total')
    )['s'] or 0


    outstanding = invoices.filter(
        status__in=[
            'draft',
            'sent',
            'partial',
            'overdue'
        ]
    ).aggregate(
        s=Sum('amount_due')
    )['s'] or 0


    overdue_count = invoices.filter(
        status='overdue'
    ).count()


    low_stock_count = Product.objects.filter(
        business=business,
        stock_quantity__lte=F('low_stock_alert')
    ).count()


    # =========================================================
    # MONTH OVER MONTH CHANGE
    # =========================================================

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


    # =========================================================
    # REVENUE VS EXPENSES - LAST 6 MONTHS
    # =========================================================

    months_data = []

    for i in range(5, -1, -1):

        d = today.replace(day=1) - timedelta(
            days=i * 28
        )

        m_start = d.replace(day=1)

        m_end = (
            m_start + timedelta(days=32)
        ).replace(day=1)


        rev = invoices.filter(
            invoice_date__gte=m_start,
            invoice_date__lt=m_end
        ).aggregate(
            s=Sum('grand_total')
        )['s'] or 0


        exp = Expense.objects.filter(
            business=business,
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(
            s=Sum('amount')
        )['s'] or 0


        months_data.append({
            'month': m_start.strftime('%b %Y'),
            'revenue': float(rev),
            'expense': float(exp),
            'profit': float(rev) - float(exp),
        })


    # =========================================================
    # INVOICE STATUS DISTRIBUTION
    # =========================================================

    status_dist = list(
        invoices.values(
            'status'
        ).annotate(
            count=Count('id'),
            total=Sum('grand_total')
        )
    )


    # =========================================================
    # TOP PRODUCTS BY REVENUE
    # =========================================================

    from billing.models import InvoiceItem

    top_products = list(
        InvoiceItem.objects.filter(
            invoice__business=business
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
            'name': p['product__name'],
            'revenue': float(p['total_revenue']),
            'qty': float(p['total_qty']),
        }

        for p in top_products

    ]


    # =========================================================
    # RECENT INVOICES
    # =========================================================

    recent_invoices = invoices.select_related(
        'customer'
    ).order_by(
        '-created_at'
    )[:8]


    # =========================================================
    # DASHBOARD CONTEXT
    # =========================================================

    context = {

        'kpis': kpis,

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

    today = timezone.now().date()

    invoices = Invoice.objects.filter(
        business=business
    )

    data = []


    # =========================================================
    # DAILY
    # =========================================================

    if period == 'daily':

        for i in range(29, -1, -1):

            d = today - timedelta(
                days=i
            )


            rev = invoices.filter(
                invoice_date=d
            ).aggregate(
                s=Sum('grand_total')
            )['s'] or 0


            exp = Expense.objects.filter(
                business=business,
                date=d
            ).aggregate(
                s=Sum('amount')
            )['s'] or 0


            data.append({
                'label': d.strftime('%d %b'),
                'revenue': float(rev),
                'expense': float(exp),
            })


    # =========================================================
    # WEEKLY
    # =========================================================

    elif period == 'weekly':

        for i in range(11, -1, -1):

            week_end = today - timedelta(
                days=i * 7
            )

            week_start = week_end - timedelta(
                days=6
            )


            rev = invoices.filter(
                invoice_date__gte=week_start,
                invoice_date__lte=week_end
            ).aggregate(
                s=Sum('grand_total')
            )['s'] or 0


            exp = Expense.objects.filter(
                business=business,
                date__gte=week_start,
                date__lte=week_end
            ).aggregate(
                s=Sum('amount')
            )['s'] or 0


            data.append({
                'label': week_start.strftime('%d %b'),
                'revenue': float(rev),
                'expense': float(exp),
            })


    # =========================================================
    # MONTHLY
    # =========================================================

    elif period == 'monthly':

        for i in range(11, -1, -1):

            d = today.replace(day=1) - timedelta(
                days=i * 28
            )

            m_start = d.replace(day=1)

            m_end = (
                m_start + timedelta(days=32)
            ).replace(day=1)


            rev = invoices.filter(
                invoice_date__gte=m_start,
                invoice_date__lt=m_end
            ).aggregate(
                s=Sum('grand_total')
            )['s'] or 0


            exp = Expense.objects.filter(
                business=business,
                date__gte=m_start,
                date__lt=m_end
            ).aggregate(
                s=Sum('amount')
            )['s'] or 0


            data.append({
                'label': m_start.strftime('%b %Y'),
                'revenue': float(rev),
                'expense': float(exp),
            })


    # =========================================================
    # YEARLY
    # =========================================================

    else:

        for y in range(
            today.year - 4,
            today.year + 1
        ):

            rev = invoices.filter(
                invoice_date__year=y
            ).aggregate(
                s=Sum('grand_total')
            )['s'] or 0


            exp = Expense.objects.filter(
                business=business,
                date__year=y
            ).aggregate(
                s=Sum('amount')
            )['s'] or 0


            data.append({
                'label': str(y),
                'revenue': float(rev),
                'expense': float(exp),
            })


    # =========================================================
    # GST SUMMARY
    # =========================================================

    gst = invoices.aggregate(

        total_cgst=Sum(
            'cgst_amount'
        ),

        total_sgst=Sum(
            'sgst_amount'
        ),

        total_igst=Sum(
            'igst_amount'
        ),

    )


    # =========================================================
    # TOP CUSTOMERS
    # =========================================================

    top_customers = Customer.objects.filter(
        business=business
    ).annotate(
        total_billed=Sum(
            'invoices__grand_total'
        )
    ).order_by(
        '-total_billed'
    )[:5]


    # =========================================================
    # MONTHLY INVOICE TOTALS - LAST 12 MONTHS
    # =========================================================

    monthly_totals = []


    for i in range(11, -1, -1):

        d = today.replace(day=1) - timedelta(
            days=i * 28
        )

        m_start = d.replace(day=1)

        m_end = (
            m_start + timedelta(days=32)
        ).replace(day=1)


        month_invoices = invoices.filter(
            invoice_date__gte=m_start,
            invoice_date__lt=m_end
        )


        total = month_invoices.aggregate(
            s=Sum('grand_total')
        )['s'] or 0


        count = month_invoices.count()


        monthly_totals.append({

            'month': m_start.strftime(
                '%B %Y'
            ),

            'count': count,

            'total': total,

        })


    # =========================================================
    # TOTAL FOR 12 MONTHS
    # =========================================================

    total_12_months = sum(
        m['total']
        for m in monthly_totals
    )


    total_12_count = sum(
        m['count']
        for m in monthly_totals
    )


    # =========================================================
    # PERIOD CHOICES
    # =========================================================

    period_choices = [

        (
            'daily',
            'Daily (30 days)'
        ),

        (
            'weekly',
            'Weekly (12 weeks)'
        ),

        (
            'monthly',
            'Monthly (12 months)'
        ),

        (
            'yearly',
            'Yearly (5 years)'
        ),

    ]


    # =========================================================
    # REVENUE REPORT CONTEXT
    # =========================================================

    context = {

        'period': period,

        'period_choices': period_choices,

        'chart_data_json': json.dumps(
            data
        ),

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

    today = timezone.now().date()

    year_start = today.replace(
        month=1,
        day=1
    )


    expenses = Expense.objects.filter(
        business=business,
        date__gte=year_start
    )


    # =========================================================
    # EXPENSES BY CATEGORY
    # =========================================================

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


    # =========================================================
    # MONTHLY EXPENSES
    # =========================================================

    monthly = []


    for i in range(11, -1, -1):

        d = today.replace(day=1) - timedelta(
            days=i * 28
        )

        m_start = d.replace(day=1)

        m_end = (
            m_start + timedelta(days=32)
        ).replace(day=1)


        amt = Expense.objects.filter(
            business=business,
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(
            s=Sum('amount')
        )['s'] or 0


        monthly.append({

            'month': m_start.strftime(
                '%b %Y'
            ),

            'amount': float(amt),

        })


    # =========================================================
    # TOTAL THIS YEAR
    # =========================================================

    total_this_year = expenses.aggregate(
        s=Sum('amount')
    )['s'] or 0


    # =========================================================
    # EXPENSE ANALYTICS CONTEXT
    # =========================================================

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
