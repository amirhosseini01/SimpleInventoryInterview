from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Product
from .serializers import ProductSerializer, ProductCreateSerializer
from .services import ProductService


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet for Product CRUD operations"""
    queryset = Product.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProductCreateSerializer
        return ProductSerializer

    def get_queryset(self):
        """Filter active products by default"""
        queryset = Product.objects.all()
        is_active = self.request.query_params.get('is_active', None)
        
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        return queryset.select_related('inventory')

    def perform_create(self, serializer):
        """Create product using service layer"""
        ProductService.create_product(**serializer.validated_data)

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a product"""
        product = self.get_object()
        ProductService.deactivate_product(product)
        return Response(
            {'message': 'Product deactivated successfully'},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a product"""
        product = self.get_object()
        product.is_active = True
        product.save()
        return Response(
            {'message': 'Product activated successfully'},
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'])
    def with_stock(self, request):
        """Get all products with stock information"""
        products = ProductService.get_products_with_stock()
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)