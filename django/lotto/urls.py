from django.urls import path
from . import views

app_name = 'lotto'

urlpatterns = [
    path('', views.index, name='index'),
    path('purchase/', views.purchase, name='purchase'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('result/<int:ticket_id>/', views.check_result, name='check_result'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/draw/<int:round_id>/', views.draw, name='draw'),
    path('admin/sales/', views.sales, name='sales'),
    path('admin/winners/', views.winners, name='winners'),
]
