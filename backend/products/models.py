from django.db import models

# Create your models here.
class Product(models.Model):
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100)
    purchase_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    selling_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    minimum_stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.sku} - {self.name}"