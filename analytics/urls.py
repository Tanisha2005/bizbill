# from django.urls import path
#
# from core.urls import urlpatterns
# from . import views
#
# urlpatterns = [
#     path('dashboard/', views.dashboard, name="dashboard"),
#     path('revenue/', views.revenue_report, name = 'revenue_report'),
#     path('expenses/', views.expense_analytics, name='expense_analytics'),
# ]

from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('revenue/', views.revenue_report, name='revenue_report'),
    path('expenses/', views.expense_analytics, name='expense_analytics'),
]