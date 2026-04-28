class InventoryException(Exception):
    """Base exception for inventory operations"""
    pass


class InsufficientStockException(InventoryException):
    """Raised when there's not enough stock"""
    def __init__(self, product_name, current_quantity, requested_quantity):
        self.product_name = product_name
        self.current_quantity = current_quantity
        self.requested_quantity = requested_quantity
        super().__init__(
            f"Insufficient stock for {product_name}. "
            f"Current: {current_quantity}, Requested: {requested_quantity}"
        )


class ProductNotInInventoryException(InventoryException):
    """Raised when product has no inventory record"""
    def __init__(self, product_id):
        self.product_id = product_id
        super().__init__(f"No inventory found for product {product_id}")


class InvalidMovementTypeException(InventoryException):
    """Raised for invalid movement types"""
    def __init__(self, movement_type):
        self.movement_type = movement_type
        super().__init__(f"Invalid movement type: {movement_type}")