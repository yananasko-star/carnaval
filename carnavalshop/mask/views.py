from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from .models import Product, Category, Cart, CartItem

# --- ИНФОРМАЦИОННЫЕ СТРАНИЦЫ ---

def home(request):
    return HttpResponse("""
        <h1>Главная</h1>
        <li><a href="/about/">Об авторе</a></li>
        <li><a href="/shop/">О магазине</a></li>
        <li><a href="/catalog/">Перейти в каталог</a></li>
    """)

def about(request):
    return HttpResponse("Автор Носко Яна 87тп")

def shop_info(request):
    return HttpResponse("Магазин масок и костюмов. Лабораторная работа №18")

# --- КАТАЛОГ (Задания 2.1 и 2.2) ---

def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    query = request.GET.get('q')
    category_id = request.GET.get('category')

    if query:
        # Исправлено: добавлены двойные подчеркивания __icontains
        products = products.filter(
            Q(nameicontains=query) | Q(descriptionicontains=query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    return render(request, 'shop/product_list.html', {
        'products': products,
        'categories': categories,
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'shop/product_detail.html', {'product': product})

# --- КОРЗИНА (Задания 2.3 - 2.6) ---

@login_required
def cart_view(request):
    # Исправлено: фильтрация через cart__user (решает вашу ошибку FieldError)
    cart_items = CartItem.objects.filter(cart__user=request.user)
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    
    return render(request, 'shop/cart.html', {
        'items': cart_items, 
        'total_price': total_price
    })

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Сначала получаем или создаем корзину пользователя
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Добавляем товар в эту корзину
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        
    return redirect('mask:cart_view')

@login_required
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    
    try:
        new_qty = int(request.POST.get('quantity', 1))
        # Валидация: не больше остатка на складе
        if 0 < new_qty <= item.product.quantity_in_stock:
            item.quantity = new_qty
            item.save()
    except (ValueError, TypeError):
        pass
        
    return redirect('mask:cart_view')

@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect('mask:cart_view')