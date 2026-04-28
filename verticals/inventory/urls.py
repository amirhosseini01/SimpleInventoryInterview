from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'inventory', views.InventoryViewSet, basename='inventory')

urlpatterns = [
    # Custom endpoints
    path('api/adjust-stock/', views.adjust_stock, name='adjust-stock'),
    path(
        'api/inventory/<int:product_id>/',
        views.inventory_detail,
        name='inventory-detail'
    ),
    
    # Router URLs
    path('api/', include(router.urls)),
]