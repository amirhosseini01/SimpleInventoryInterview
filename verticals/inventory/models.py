from django.db import models
from django.core.validators import MinValueValidator


class Inventory(models.Model):
    """Inventory model tracking stock levels for products"""
    product = models.OneToOneField(
        'product.Product',
        on_delete=models.PROTECT,
        related_name='inventory'
    )
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    version = models.IntegerField(default=0)  # For optimistic locking
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Inventory'
        verbose_name_plural = 'Inventories'

    def __str__(self):
        return f"{self.product.name} - Qty: {self.quantity}"

    @property
    def is_low_stock(self):
        """Check if stock is low (less than 10)"""
        return self.quantity <= 10

    @property
    def is_out_of_stock(self):
        """Check if out of stock"""
        return self.quantity == 0


class StockMovement(models.Model):
    """Stock movement model for tracking inventory changes"""
    IN = 'IN'
    OUT = 'OUT'

    MOVEMENT_TYPE = [
        (IN, 'Stock In'),
        (OUT, 'Stock Out'),
    ]

    product = models.ForeignKey(
        'product.Product',
        on_delete=models.PROTECT,
        related_name='stock_movements'
    )
    quantity = models.PositiveIntegerField()
    movement_type = models.CharField(
        max_length=3,
        choices=MOVEMENT_TYPE
    )
    reference = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Order number or reference"
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Stock Movement'
        verbose_name_plural = 'Stock Movements'
        indexes = [
            models.Index(fields=['product', '-created_at']),
            models.Index(fields=['movement_type', '-created_at']),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.get_movement_type_display()} - {self.quantity}"