from rest_framework import serializers
from .models import Inventory, StockMovement


class StockMovementSerializer(serializers.ModelSerializer):
    """Serializer for stock movements"""
    movement_type_display = serializers.CharField(
        source='get_movement_type_display',
        read_only=True
    )
    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'product_name', 'quantity',
            'movement_type', 'movement_type_display',
            'reference', 'notes', 'created_at'
        ]
        read_only_fields = ['created_at']


class InventorySerializer(serializers.ModelSerializer):
    """Basic inventory serializer"""
    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Inventory
        fields = [
            'id', 'product', 'product_name', 'quantity',
            'is_low_stock', 'is_out_of_stock', 'updated_at'
        ]
        read_only_fields = ['updated_at']


class InventoryDetailSerializer(InventorySerializer):
    """Detailed inventory serializer with history"""
    stock_history = serializers.SerializerMethodField()
    total_stock_in = serializers.SerializerMethodField()
    total_stock_out = serializers.SerializerMethodField()

    class Meta(InventorySerializer.Meta):
        fields = InventorySerializer.Meta.fields + [
            'stock_history', 'total_stock_in', 'total_stock_out'
        ]

    def get_stock_history(self, obj):
        """Get recent stock movements"""
        from .services import InventoryService
        
        movements = InventoryService.get_stock_history(
            obj.product_id, limit=20
        )
        return StockMovementSerializer(movements, many=True).data

    def get_total_stock_in(self, obj):
        """Get total stock added"""
        from .models import StockMovement
        from django.db.models import Sum
        
        return StockMovement.objects.filter(
            product=obj.product,
            movement_type=StockMovement.IN
        ).aggregate(total=Sum('quantity'))['total'] or 0

    def get_total_stock_out(self, obj):
        """Get total stock removed"""
        from .models import StockMovement
        from django.db.models import Sum
        
        return StockMovement.objects.filter(
            product=obj.product,
            movement_type=StockMovement.OUT
        ).aggregate(total=Sum('quantity'))['total'] or 0


class StockAdjustmentSerializer(serializers.Serializer):
    """Serializer for stock adjustment requests"""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    movement_type = serializers.ChoiceField(
        choices=[('IN', 'Increase'), ('OUT', 'Decrease')]
    )
    reference = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )
    notes = serializers.CharField(
        required=False,
        allow_blank=True
    )

    def validate_product_id(self, value):
        """Validate that product exists"""
        from product.models import Product
        
        if not Product.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError(
                "Product does not exist or is inactive"
            )
        return value