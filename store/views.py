import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from .models import Category, Product, Cart, CartItem, Order, OrderItem, Review, JournalPost
from .forms import CheckoutForm, ReviewForm, ContactForm, UserRegistrationForm


def _get_or_create_cart(request):
    """Utility to retrieve or create the active cart based on session key."""
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    cart, _ = Cart.objects.get_or_create(session_key=session_key)
    return cart


def index(request):
    """
    Homepage view with full editorial hero, 3-column curated stories,
    featured products, signature banner, journal teasers.
    """
    featured_products = Product.objects.filter(is_featured=True)[:8]
    new_arrivals = Product.objects.filter(is_new=True)[:4]
    if not new_arrivals.exists():
        new_arrivals = Product.objects.all()[:4]

    # Top-pick: the most featured pendant/necklace for the butterfly reveal
    top_pick = (
        Product.objects.filter(is_featured=True, category__slug='necklaces').first()
        or Product.objects.filter(is_featured=True).first()
        or Product.objects.first()
    )

    categories = Category.objects.all()
    journal_posts = JournalPost.objects.all()[:3]

    context = {
        'featured_products': featured_products,
        'new_arrivals': new_arrivals,
        'categories': categories,
        'journal_posts': journal_posts,
        'top_pick': top_pick,
    }
    return render(request, 'store/index.html', context)


def shop(request, category_slug=None):
    """
    Catalog/Shop view with category filtering, sorting, and price range.
    """
    category = None
    categories = Category.objects.all()
    products = Product.objects.all()

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    sort = request.GET.get('sort', 'newest')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    context = {
        'selected_category': category,
        'categories': categories,
        'products': products,
        'current_sort': sort,
        'total_count': products.count(),
    }
    return render(request, 'store/shop.html', context)


def product_detail(request, slug):
    """
    Product detail page featuring high-res visuals, materials breakdown,
    reviews, review form, and curated pairings.
    """
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    reviews = product.reviews.all()
    
    review_form = ReviewForm()
    if request.method == 'POST' and 'submit_review' in request.POST:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.save()
            messages.success(request, "Your intimate reflection has been shared. Thank you.")
            return redirect('store:product_detail', slug=product.slug)

    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
        'review_form': review_form,
    }
    return render(request, 'store/product_detail.html', context)


def add_to_cart(request, product_id):
    """
    AJAX and standard POST handler to add items to the cart.
    """
    product = get_object_or_404(Product, id=product_id)
    cart = _get_or_create_cart(request)
    
    quantity = 1
    if request.method == 'POST':
        try:
            if request.content_type == 'application/json':
                data = json.loads(request.body or '{}')
                quantity = int(data.get('quantity', 1))
            else:
                quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 1

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json' or request.GET.get('format') == 'json':
        return JsonResponse({
            'success': True,
            'message': f"‘{product.name}’ added to your collection.",
            'cart_count': cart.get_total_quantity,
            'cart_total': str(cart.get_total),
            'item_name': product.name,
            'item_price': str(product.current_price),
            'item_quantity': cart_item.quantity,
        })

    messages.success(request, f"Added ‘{product.name}’ to your cart.")
    return redirect('store:cart_detail')


def remove_from_cart(request, item_id):
    """
    Remove an item completely from the session cart.
    """
    cart = _get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    product_name = cart_item.product.name
    cart_item.delete()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': f"Removed ‘{product_name}’ from your cart.",
            'cart_count': cart.get_total_quantity,
            'cart_total': str(cart.get_total),
        })

    messages.info(request, f"Removed ‘{product_name}’ from your collection.")
    return redirect('store:cart_detail')


def update_cart_quantity(request, item_id):
    """
    AJAX handler to dynamically increment/decrement cart item quantity.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid method'}, status=400)

    cart = _get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body or '{}')
            quantity = int(data.get('quantity', 1))
        else:
            quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity <= 0:
        cart_item.delete()
        item_total = '0.00'
        is_deleted = True
    else:
        cart_item.quantity = quantity
        cart_item.save()
        item_total = str(cart_item.get_cost)
        is_deleted = False

    return JsonResponse({
        'success': True,
        'is_deleted': is_deleted,
        'item_id': item_id,
        'item_total': item_total,
        'cart_count': cart.get_total_quantity,
        'cart_total': str(cart.get_total),
    })


def cart_detail(request):
    """
    Full bag/cart overview page.
    """
    cart = _get_or_create_cart(request)
    items = cart.items.select_related('product').all()
    subtotal = cart.get_total
    shipping = Decimal('0.00') if subtotal >= 150 or subtotal == 0 else Decimal('15.00')
    grand_total = subtotal + shipping

    context = {
        'cart': cart,
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'grand_total': grand_total,
        'free_shipping_threshold': 150,
        'free_shipping_difference': max(Decimal('0.00'), Decimal('150.00') - subtotal) if subtotal > 0 else Decimal('150.00'),
    }
    return render(request, 'store/cart.html', context)


def checkout(request):
    """
    Checkout page that saves the order to database, generates order number,
    records order items, empties the cart, and redirects to confirmation.
    """
    cart = _get_or_create_cart(request)
    items = cart.items.select_related('product').all()

    if not items.exists():
        messages.warning(request, "Your cart is currently empty.")
        return redirect('store:shop')

    subtotal = cart.get_total
    shipping = Decimal('0.00') if subtotal >= 150 else Decimal('15.00')
    grand_total = subtotal + shipping

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.total = grand_total
            order.save()

            # Create OrderItems
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    product_name=item.product.name,
                    quantity=item.quantity,
                    price=item.product.current_price
                )

            # Clear cart items
            cart.items.all().delete()

            # Store order ID in session for confirmation retrieval
            request.session['last_order_id'] = order.id
            messages.success(request, f"Order #{order.order_number} confirmed with gratitude.")
            return redirect('store:order_confirmation', order_number=order.order_number)
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
                'email': request.user.email,
            }
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart': cart,
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'grand_total': grand_total,
    }
    return render(request, 'store/checkout.html', context)


def order_confirmation(request, order_number):
    """
    Order receipt & success confirmation.
    """
    order = get_object_or_404(Order, order_number=order_number)
    context = {
        'order': order,
        'items': order.items.all(),
    }
    return render(request, 'store/order_confirmation.html', context)


def about(request):
    """
    Brand philosophy, sustainable demi-fine metallurgy, and artisan narrative.
    """
    return render(request, 'store/about.html')


def journal(request):
    """
    Editorial journal / cultural dialogues on form, light, and craftsmanship.
    """
    posts = JournalPost.objects.all()
    context = {
        'posts': posts,
    }
    return render(request, 'store/journal.html', context)


def journal_detail(request, slug):
    """
    Individual journal post view.
    """
    post = get_object_or_404(JournalPost, slug=slug)
    related_posts = JournalPost.objects.exclude(id=post.id)[:2]
    context = {
        'post': post,
        'related_posts': related_posts,
    }
    return render(request, 'store/journal_detail.html', context)


def search(request):
    """
    Global search across products and collections.
    """
    query = request.GET.get('q', '').strip()
    products = Product.objects.none()

    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(material__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()

    context = {
        'query': query,
        'products': products,
        'results_count': products.count(),
    }
    return render(request, 'store/shop.html', {
        **context,
        'search_mode': True,
        'categories': Category.objects.all(),
    })


def contact(request):
    """
    Concierge contact & custom atelier appointments.
    """
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, "Your message has reached our private concierge. We shall reply within 24 hours.")
            return redirect('store:contact')
    else:
        form = ContactForm()

    return render(request, 'store/contact.html', {'form': form})


def register_view(request):
    """Customer registration view."""
    if request.user.is_authenticated:
        return redirect('store:index')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, "Welcome to the cyan circle.")
            return redirect('store:index')
    else:
        form = UserRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    """Customer login view."""
    if request.user.is_authenticated:
        return redirect('store:index')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next', 'store:index')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """Customer logout view."""
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect('store:index')
