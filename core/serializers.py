from rest_framework import serializers
from .models import Product, Inventory, StockMovement

class StockMovementSerializer(serializers.ModelSerializer):
    movement_type_display = serializers.CharField(
        source='get_movement_type_display', 
        read_only=True
    )
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'quantity', 'movement_type',
            'movement_type_display', 'created_at'
        ]
        read_only_fields = ['created_at']


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = Inventory
        fields = ['id', 'product', 'product_name', 'quantity', 'updated_at']
        read_only_fields = ['updated_at']


class InventoryDetailSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    stock_history = serializers.SerializerMethodField()
    
    class Meta:
        model = Inventory
        fields = [
            'id', 'product', 'product_name', 'quantity', 
            'updated_at', 'stock_history'
        ]
        read_only_fields = ['updated_at']
    
    def get_stock_history(self, obj):
        """Get all stock movements for this product"""
        movements = StockMovement.objects.filter(
            product=obj.product
        ).order_by('-created_at')
        return StockMovementSerializer(movements, many=True).data


class StockAdjustmentSerializer(serializers.Serializer):
    """Serializer for increasing/decreasing stock"""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    movement_type = serializers.ChoiceField(
        choices=[('IN', 'Increase'), ('OUT', 'Decrease')]
    )
    
    def validate_product_id(self, value):
        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("Product does not exist")
        return value