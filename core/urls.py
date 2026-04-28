from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

urlpatterns = [
    path('api/adjust-stock/', views.adjust_stock, name='adjust-stock'),
    path('api/inventory/<int:product_id>/history/', 
         views.inventory_with_history, 
         name='inventory-history'),
    
    path('api/', include(router.urls)),
]