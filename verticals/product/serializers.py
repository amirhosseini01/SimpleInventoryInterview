from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    """Basic product serializer"""
    current_stock = serializers.IntegerField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'sku', 'description',
            'is_active', 'current_stock', 'is_in_stock',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating products"""
    
    class Meta:
        model = Product
        fields = ['name', 'sku', 'description', 'is_active']

    def validate_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Product name must be at least 2 characters")
        return value.strip()