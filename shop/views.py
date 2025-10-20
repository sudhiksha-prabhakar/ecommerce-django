from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Order, OrderItem
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User


# ---------------------------
# Product Views
# ---------------------------

def product_list(request):
    """Display all products with cart count."""
    products = Product.objects.all()
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values())
    return render(request, 'shop/product_list.html', {
        'products': products,
        'cart_count': cart_count
    })


def product_detail(request, pk):
    """Show details of a single product."""
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values())
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'cart_count': cart_count
    })

# ---------------------------
# Cart Views
# ---------------------------

@login_required
def add_to_cart(request, pk):
    """Add a product to the session-based cart."""
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})

    if str(pk) in cart:
        cart[str(pk)] += 1
    else:
        cart[str(pk)] = 1

    request.session['cart'] = cart
    return redirect('view_cart')


@login_required
def view_cart(request):
    """Display cart contents and total amount."""
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for pk, quantity in cart.items():
        product = get_object_or_404(Product, pk=pk)
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': product.price * quantity
        })
        total += product.price * quantity

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def update_cart(request, pk, action):
    """Update cart: increase, decrease, or remove items."""
    cart = request.session.get('cart', {})
    if str(pk) in cart:
        if action == 'increase':
            cart[str(pk)] += 1
        elif action == 'decrease':
            cart[str(pk)] -= 1
            if cart[str(pk)] <= 0:
                cart.pop(str(pk))
        elif action == 'remove':
            cart.pop(str(pk))
    request.session['cart'] = cart
    return redirect('view_cart')

# ---------------------------
# Checkout and Order Views
# ---------------------------

@login_required
def checkout(request):
    """Process the order and clear the cart."""
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('product_list')  # nothing to checkout

    total = 0
    for pk, quantity in cart.items():
        product = get_object_or_404(Product, pk=pk)
        total += product.price * quantity

    # Create Order
    order = Order.objects.create(user=request.user, total_amount=total)

    # Create OrderItems
    for pk, quantity in cart.items():
        product = get_object_or_404(Product, pk=pk)
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            subtotal=product.price * quantity
        )

    # Clear cart
    request.session['cart'] = {}

    return render(request, 'shop/order_success.html', {'order': order})

# ---------------------------
# User Authentication Views
# ---------------------------






def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')





@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/my_orders.html', {'orders': orders})

def user_register(request):
    if request.method == "POST":
        username = request.POST['username']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        # Check if passwords match
        if password1 != password2:
            messages.error(request, "Passwords do not match!")
            return redirect('register')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('register')

        # Create the user
        user = User.objects.create_user(username=username, password=password1)
        user.save()
        messages.success(request, "Account created successfully!")
        return redirect('login')

    return render(request, 'shop/register.html')

def user_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome {username}!")
            return redirect('product_list')
        else:
            messages.error(request, "Invalid username or password!")
            return redirect('login')

    return render(request, 'shop/login.html')

