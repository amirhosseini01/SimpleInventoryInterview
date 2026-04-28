from django.db import transaction, models
from django.db.models import F
from django.db import IntegrityError

from .models import Inventory, StockMovement
from .exceptions import (
    InsufficientStockException,
    ProductNotInInventoryException
)


class InventoryService:
    """Service layer for inventory operations"""

    @staticmethod
    def get_inventory(product_id):
        """Get inventory for a product"""
        try:
            return Inventory.objects.select_related('product').get(
                product_id=product_id
            )
        except Inventory.DoesNotExist:
            raise ProductNotInInventoryException(product_id)

    @staticmethod
    def get_or_create_inventory(product_id):
        """Get or create inventory for a product"""
        inventory, created = Inventory.objects.get_or_create(
            product_id=product_id,
            defaults={'quantity': 0}
        )
        return inventory

    @staticmethod
    @transaction.atomic
    def add_stock(product_id, quantity, reference=None, notes=None):
        """Add stock to inventory"""
        # Try to update existing inventory
        updated = Inventory.objects.filter(
            product_id=product_id
        ).update(
            quantity=F('quantity') + quantity,
            version=F('version') + 1,
            updated_at=models.functions.Now()
        )
        
        # If no inventory exists, create one
        if not updated:
            Inventory.objects.create(
                product_id=product_id,
                quantity=quantity
            )
        
        # Create stock movement record
        movement = StockMovement.objects.create(
            product_id=product_id,
            quantity=quantity,
            movement_type=StockMovement.IN,
            reference=reference,
            notes=notes
        )
        
        # Get updated inventory
        inventory = Inventory.objects.get(product_id=product_id)
        
        return inventory, movement

    @staticmethod
    @transaction.atomic
    def remove_stock(product_id, quantity, reference=None, notes=None):
        """Remove stock from inventory"""
        # Atomically check and update stock
        updated = Inventory.objects.filter(
            product_id=product_id,
            quantity__gte=quantity
        ).update(
            quantity=F('quantity') - quantity,
            version=F('version') + 1,
            updated_at=models.functions.Now()
        )
        
        if not updated:
            # Check why it failed
            try:
                inventory = Inventory.objects.get(product_id=product_id)
                raise InsufficientStockException(
                    inventory.product.name,
                    inventory.quantity,
                    quantity
                )
            except Inventory.DoesNotExist:
                raise ProductNotInInventoryException(product_id)
        
        # Create stock movement record
        movement = StockMovement.objects.create(
            product_id=product_id,
            quantity=quantity,
            movement_type=StockMovement.OUT,
            reference=reference,
            notes=notes
        )
        
        # Get updated inventory
        inventory = Inventory.objects.get(product_id=product_id)
        
        return inventory, movement

    @staticmethod
    def get_stock_history(product_id, limit=50):
        """Get stock movement history for a product"""
        return StockMovement.objects.filter(
            product_id=product_id
        ).select_related('product').order_by('-created_at')[:limit]

    @staticmethod
    def get_stock_summary(product_id):
        """Get stock summary with totals"""
        from django.db.models import Sum, Q
        
        movements = StockMovement.objects.filter(product_id=product_id)
        
        summary = movements.aggregate(
            total_in=Sum('quantity', filter=Q(movement_type=StockMovement.IN)),
            total_out=Sum('quantity', filter=Q(movement_type=StockMovement.OUT)),
            total_movements=models.Count('id')
        )
        
        return summary