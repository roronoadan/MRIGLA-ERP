from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from products.models import Product, Category
from .models import StockMovement

User = get_user_model()

class InventoryTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='inventoryuser', 
            password='testpassword',
            role='MANAGER'
        )
        response = self.client.post(reverse('token_obtain_pair'), {
            'username': 'inventoryuser',
            'password': 'testpassword'
        })
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

        self.category = Category.objects.create(name='Tools')
        self.product = Product.objects.create(
            sku='TOOL-01',
            name='Hammer',
            category=self.category,
            purchase_price='10.00',
            selling_price='20.00',
            current_stock=0
        )

    def test_stock_in_increases_stock(self):
        url = reverse('stockmovement-list')
        data = {
            'product': self.product.id,
            'movement_type': 'IN',
            'quantity': 50,
            'notes': 'Initial stock'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.product.refresh_from_db()
        self.assertEqual(self.product.current_stock, 50)
        self.assertEqual(response.data['created_by'], self.user.id)

    def test_stock_out_decreases_stock(self):
        # Add initial stock
        StockMovement.objects.create(
            product=self.product,
            movement_type='IN',
            quantity=50,
            created_by=self.user
        )
        
        url = reverse('stockmovement-list')
        # Even if frontend sends positive quantity for OUT, backend makes it negative
        data = {
            'product': self.product.id,
            'movement_type': 'OUT',
            'quantity': 10,
            'notes': 'Sold items'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.product.refresh_from_db()
        self.assertEqual(self.product.current_stock, 40)

    def test_prevent_negative_stock(self):
        url = reverse('stockmovement-list')
        data = {
            'product': self.product.id,
            'movement_type': 'OUT',
            'quantity': 10,
            'notes': 'Sold items without stock'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Cannot sell more stock than available', str(response.data))
