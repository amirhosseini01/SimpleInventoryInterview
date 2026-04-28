from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response

from .models import Inventory, StockMovement
from .serializers import (
    InventorySerializer,
    InventoryDetailSerializer,
    StockMovementSerializer,
    StockAdjustmentSerializer
)
from .services import InventoryService
from .exceptions import (
    InsufficientStockException,
    ProductNotInInventoryException
)


@api_view(['POST'])
def adjust_stock(request):
    """
    Endpoint to increase or decrease stock
    POST /api/adjust-stock/
    {
        "product_id": 1,
        "quantity": 5,
        "movement_type": "IN",
        "reference": "PO-1234",
        "notes": "New shipment"
    }
    """
    serializer = StockAdjustmentSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    
    validated_data = serializer.validated_data
    product_id = validated_data['product_id']
    quantity = validated_data['quantity']
    movement_type = validated_data['movement_type']
    reference = validated_data.get('reference', '')
    notes = validated_data.get('notes', '')
    
    try:
        if movement_type == 'IN':
            inventory, movement = InventoryService.add_stock(
                product_id=product_id,
                quantity=quantity,
                reference=reference,
                notes=notes
            )
        else:
            inventory, movement = InventoryService.remove_stock(
                product_id=product_id,
                quantity=quantity,
                reference=reference,
                notes=notes
            )
        
        return Response({
            'message': 'Stock adjusted successfully',
            'inventory': InventorySerializer(inventory).data,
            'movement': StockMovementSerializer(movement).data
        }, status=status.HTTP_200_OK)
        
    except InsufficientStockException as e:
        return Response({
            'error': str(e),
            'current_quantity': e.current_quantity,
            'requested_quantity': e.requested_quantity
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except ProductNotInInventoryException as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def inventory_detail(request, product_id):
    """
    Get inventory with stock history
    GET /api/inventory/{product_id}/
    """
    try:
        inventory = InventoryService.get_inventory(product_id)
        serializer = InventoryDetailSerializer(inventory)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except ProductNotInInventoryException:
        # Return empty inventory if product exists but no inventory
        from product.models import Product
        from django.shortcuts import get_object_or_404
        
        product = get_object_or_404(Product, id=product_id, is_active=True)
        inventory = InventoryService.get_or_create_inventory(product_id)
        serializer = InventoryDetailSerializer(inventory)
        return Response(serializer.data, status=status.HTTP_200_OK)


class InventoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing inventory"""
    queryset = Inventory.objects.select_related('product').all()
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return InventoryDetailSerializer
        return InventorySerializer

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Get stock movement history"""
        inventory = self.get_object()
        movements = InventoryService.get_stock_history(inventory.product_id)
        serializer = StockMovementSerializer(movements, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        """Get stock summary"""
        inventory = self.get_object()
        summary = InventoryService.get_stock_summary(inventory.product_id)
        return Response(summary)

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Get all products with low stock"""
        low_stock_items = Inventory.objects.filter(
            quantity__lte=10
        ).select_related('product')
        serializer = self.get_serializer(low_stock_items, many=True)
        return Response(serializer.data)