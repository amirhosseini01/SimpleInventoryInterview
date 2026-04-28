from django.db import transaction
from .models import Product


class ProductService:
    """Service layer for product operations"""

    @staticmethod
    def create_product(name, sku=None, description=None, is_active=True):
        """Create a new product"""
        product = Product.objects.create(
            name=name.strip(),
            sku=sku,
            description=description,
            is_active=is_active
        )
        return product

    @staticmethod
    def update_product(product, **kwargs):
        """Update product details"""
        allowed_fields = ['name', 'sku', 'description', 'is_active']
        for field, value in kwargs.items():
            if field in allowed_fields:
                setattr(product, field, value)
        product.save()
        return product

    @staticmethod
    def get_products_with_stock():
        """Get all products with their stock information"""
        return Product.objects.select_related('inventory').filter(is_active=True)

    @staticmethod
    def deactivate_product(product):
        """Soft delete a product"""
        product.is_active = False
        product.save()
        return product