from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from store.models import Category, Product, Cart, CartItem, Order, OrderItem, Review, JournalPost


class StoreViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(
            name="Rings",
            slug="rings",
            description="Sculptural rings."
        )
        self.product = Product.objects.create(
            category=self.category,
            name="The Sovereign Signet Ring",
            slug="the-sovereign-signet-ring",
            material="18K Gold Vermeil",
            description="Exquisite signet ring.",
            price=Decimal("195.00"),
            stock=10,
            is_featured=True,
            is_new=True
        )
        self.journal_post = JournalPost.objects.create(
            title="The Art of Slow Adornment",
            slug="art-of-slow-adornment",
            author="Cyan Editorial",
            read_time="4 min read",
            excerpt="Excerpt on slow jewelry.",
            content="Full essay content on craftsmanship and wear."
        )

    def test_index_page(self):
        response = self.client.get(reverse('store:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A Deeper")
        self.assertContains(response, "Beauty")
        self.assertContains(response, "The Sovereign Signet Ring")
        self.assertContains(response, "cyan")

    def test_shop_page(self):
        response = self.client.get(reverse('store:shop'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Sovereign Signet Ring")

    def test_shop_by_category(self):
        response = self.client.get(reverse('store:shop_by_category', args=[self.category.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.category.name)

    def test_product_detail_page(self):
        response = self.client.get(reverse('store:product_detail', args=[self.product.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)
        self.assertContains(response, "$195.00")

    def test_add_to_cart_ajax(self):
        url = reverse('store:add_to_cart', args=[self.product.id])
        response = self.client.post(
            url,
            data={'quantity': 2},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['cart_count'], 2)
        self.assertEqual(data['cart_total'], "390.00")

    def test_cart_detail_and_update(self):
        # Add item first
        self.client.post(reverse('store:add_to_cart', args=[self.product.id]), {'quantity': 1})
        response = self.client.get(reverse('store:cart_detail'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)

        # Get cart item ID
        session_key = self.client.session.session_key
        cart = Cart.objects.get(session_key=session_key)
        cart_item = cart.items.first()

        # Update quantity via AJAX
        update_url = reverse('store:update_cart_quantity', args=[cart_item.id])
        update_response = self.client.post(
            update_url,
            data={'quantity': 3},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.json()['cart_count'], 3)

        # Remove item
        remove_url = reverse('store:remove_from_cart', args=[cart_item.id])
        remove_response = self.client.post(remove_url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(remove_response.status_code, 200)
        self.assertEqual(remove_response.json()['cart_count'], 0)

    def test_checkout_process(self):
        # Add to cart
        self.client.post(reverse('store:add_to_cart', args=[self.product.id]), {'quantity': 1})

        # Submit checkout form
        checkout_url = reverse('store:checkout')
        post_data = {
            'name': 'Isolde Vance',
            'email': 'isolde@example.com',
            'phone': '+1 555-0192',
            'address': '720 Fifth Avenue',
            'city': 'New York',
            'state': 'NY',
            'zip': '10019',
            'country': 'United States'
        }
        response = self.client.post(checkout_url, data=post_data, follow=True)
        self.assertEqual(response.status_code, 200)
        
        # Verify order created
        order = Order.objects.get(email='isolde@example.com')
        self.assertEqual(order.name, 'Isolde Vance')
        self.assertEqual(order.items.count(), 1)
        self.assertContains(response, order.order_number)

        # Verify cart was cleared
        session_key = self.client.session.session_key
        cart = Cart.objects.get(session_key=session_key)
        self.assertEqual(cart.items.count(), 0)

    def test_search_view(self):
        response = self.client.get(reverse('store:search') + '?q=Sovereign')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Sovereign Signet Ring")

    def test_about_page(self):
        response = self.client.get(reverse('store:about'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A Deeper Kind of Beauty")

    def test_journal_views(self):
        # Journal list
        response = self.client.get(reverse('store:journal'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.journal_post.title)

        # Journal detail
        response = self.client.get(reverse('store:journal_detail', args=[self.journal_post.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.journal_post.title)

    def test_contact_page(self):
        response = self.client.get(reverse('store:contact'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Atelier Concierge")
