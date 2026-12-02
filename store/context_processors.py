from .models import Cart, Category

def cart_processor(request):
    """
    Context processor to make cart details and product categories
    globally accessible across all templates.
    """
    categories = Category.objects.all()
    session_key = request.session.session_key
    cart_item_count = 0
    cart_total = 0
    cart = None

    if session_key:
        try:
            cart = Cart.objects.prefetch_related('items__product').get(session_key=session_key)
            cart_item_count = cart.get_total_quantity
            cart_total = cart.get_total
        except Cart.DoesNotExist:
            cart = None

    return {
        'cart': cart,
        'cart_item_count': cart_item_count,
        'cart_total': cart_total,
        'nav_categories': categories,
    }
