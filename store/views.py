from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Category, Cart, Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-id')
    return render(request, 'my_orders.html', {'orders': orders})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart')


@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def increase_quantity(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.quantity += 1
    item.save()
    return redirect('cart')


@login_required
def decrease_quantity(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)

    if item.quantity > 1:
        item.quantity -= 1
        item.save()

    return redirect('cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.delete()
    return redirect('cart')


# ✅ CHECKOUT
@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)

    if request.method == "POST":

        full_name = request.POST.get('full_name')
        address = request.POST.get('address')
        city = request.POST.get('city')
        phone = request.POST.get('phone')
        payment_method = request.POST.get('payment_method')

        if not payment_method:
            return render(request, 'checkout.html', {
                'cart_items': cart_items,
                'total': total,
                'error': 'Please select payment method.'
            })

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            address=address,
            city=city,
            phone=phone,
            payment_method=payment_method
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # If COD → Direct Success
        if payment_method == "COD":
            cart_items.delete()
            return redirect('order_success')

        # If UPI → Go to fake payment page
        return redirect('fake_payment', order_id=order.id)

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

def fake_payment(request, order_id):
    """
    Fake payment view: Simulates a successful UPI payment.
    """
    if request.method == 'POST':
        # Clear cart (or do any other fake payment action)
        request.session['cart'] = []
        messages.success(request, f"Payment Successful for Order {order_id} (Fake Payment)")
        return redirect('home')  # Redirect to home or orders page

    # Pass order object (or just id) to template
    order = {'id': order_id}  # simple dict for demo
    return render(request, 'fake_payment.html', {'order': order})

@login_required
def order_success(request):
    return render(request, 'order_success.html')

def shop(request):
    return render(request, "shop.html")


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')

def register(request):
    if request.method == "POST":

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        user.save()

        messages.success(request, "Registration successful")
        login(request, user)

        return redirect('home')

    return render(request, 'register.html')

def home(request):

    category = request.GET.get('category')

    if category:
        products = Product.objects.filter(category__name__iexact=category)
    else:
        products = Product.objects.all()

    return render(request,'home.html',{'products':products})