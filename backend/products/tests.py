from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from .models import Category, Product

User = get_user_model()

class ProductAndCategoryTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser', 
            password='testpassword',
            role='MANAGER'
        )
        # Authenticate client
        response = self.client.post(reverse('token_obtain_pair'), {
            'username': 'testuser',
            'password': 'testpassword'
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def test_create_category(self):
        url = reverse('category-list')
        data = {'name': 'Electronics', 'description': 'Gadgets and devices'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(Category.objects.get().name, 'Electronics')

    def test_create_product(self):
        category = Category.objects.create(name='Electronics')
        url = reverse('product-list')
        data = {
            'sku': 'ELEC-001',
            'name': 'Smartphone',
            'category': category.id,
            'purchase_price': '300.00',
            'selling_price': '500.00',
            'minimum_stock': 10
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(Product.objects.get().sku, 'ELEC-001')

    def test_unauthorized_access(self):
        # Clear credentials
        self.client.credentials()
        url = reverse('category-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
