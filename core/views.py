from django.db import transaction, models
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.generics import get_object_or_404
from django.db.models import F
from .models import Product, Inventory, StockMovement
from .serializers import (
    InventorySerializer, 
    InventoryDetailSerializer,
    StockAdjustmentSerializer,
    StockMovementSerializer
)


@api_view(['POST'])
def adjust_stock(request):
    serializer = StockAdjustmentSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    validated_data = serializer.validated_data
    product_id = validated_data['product_id']
    quantity = validated_data['quantity']
    movement_type = validated_data['movement_type']
    
    return adjust_stock_db_transaction(product_id, quantity, movement_type)


def adjust_stock_db_transaction(product_id, quantity, movement_type):
    try:
        with transaction.atomic():
            if movement_type == 'OUT':
                updated = Inventory.objects.filter(
                    product_id=product_id,
                    quantity__gte=quantity
                ).update(
                    quantity=F('quantity') - quantity,
                    updated_at=models.functions.Now()
                )
                
                if not updated:
                    try:
                        inventory = Inventory.objects.get(product_id=product_id)
                        return Response(
                            {'error': f'Insufficient stock. Current: {inventory.quantity}'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    except Inventory.DoesNotExist:
                        return Response(
                            {'error': 'No inventory for this product'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
            else:
                updated = Inventory.objects.filter(
                    product_id=product_id
                ).update(
                    quantity=F('quantity') + quantity,
                    updated_at=models.functions.Now()
                )
                
                if not updated:
                    Inventory.objects.create(
                        product_id=product_id,
                        quantity=quantity
                    )
            
            movement = StockMovement.objects.create(
                product_id=product_id,
                quantity=quantity,
                movement_type=movement_type
            )
            
            inventory = Inventory.objects.get(product_id=product_id)
            
            return Response({
                'message': 'Stock adjusted successfully',
                'inventory': InventorySerializer(inventory).data,
                'movement': StockMovementSerializer(movement).data
            }, status=status.HTTP_200_OK)
            
    except IntegrityError:
        return Response(
            {'error': 'Database integrity error'},
            status=status.HTTP_409_CONFLICT
        )

@api_view(['GET'])
def inventory_with_history(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        inventory, created = Inventory.objects.get_or_create(
            product=product,
            defaults={'quantity': 0}
        )
        
        serializer = InventoryDetailSerializer(inventory)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except Product.DoesNotExist:
        return Response(
            {'error': 'Product not found'},
            status=status.HTTP_404_NOT_FOUND
        )