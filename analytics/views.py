from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard(request):
    return render(request, 'analytics/dashboard.html', {})


@login_required
def revenue_report(request):
    return render(request, 'analytics/revenue_report.html', {})


@login_required
def expense_analytics(request):
    return render(request, 'analytics/expense_analytics.html', {})