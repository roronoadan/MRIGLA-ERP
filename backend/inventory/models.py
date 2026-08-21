from django.db import models
from products.models import Product
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError

User = get_user_model()

class StockMovement(models.Model):
    MOVEMENT_TYPES = (
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
        ('ADJUST', 'Adjustment'),
    )

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='stock_movements')
    movement_type = models.CharField(max_length=10, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.quantity == 0:
            raise ValidationError("Quantity cannot be zero.")
            
        if self.movement_type == 'IN' and self.quantity < 0:
            raise ValidationError("Stock IN must have positive quantity.")
            
        if self.movement_type == 'OUT':
            if self.quantity > 0:
                self.quantity = -self.quantity # Ensure it's negative
            
            # Check if there is enough stock
            if self.product.current_stock + self.quantity < 0:
                raise ValidationError(f"Cannot sell more stock than available. Current stock: {self.product.current_stock}")

    def save(self, *args, **kwargs):
        self.clean()
        is_new = self.pk is None
        
        super().save(*args, **kwargs)
        
        # Update product stock automatically
        if is_new:
            self.product.current_stock += self.quantity
            self.product.save()

    def __str__(self):
        return f"{self.movement_type} - {self.product.name} ({self.quantity})"
