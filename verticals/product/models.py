from django.db import models


class Product(models.Model):
    """Product model representing items in inventory"""
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=50, unique=True, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return self.name

    @property
    def current_stock(self):
        """Get current stock quantity from inventory"""
        try:
            return self.inventory.quantity
        except Exception:
            return 0

    @property
    def is_in_stock(self):
        """Check if product has stock"""
        return self.current_stock > 0