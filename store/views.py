
from decimal import Decimal
import uuid
import re
from datetime import timedelta

from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.db import transaction
from django.core.cache import cache
from django.utils import timezone

from .models import (
    Collection,
    Product,
    Order,
    OrderItem,
    BlockedIP,
)


# =========================
# التحقق من رقم الهاتف العراقي
# =========================

def normalize_iraqi_phone(phone):
    """
    تحويل صيغ الهاتف العراقية إلى صيغة محلية موحدة:
    07XXXXXXXXX
    """

    if not phone:
        return None

    phone = phone.strip()

    # تحويل الأرقام العربية والفارسية إلى أرقام إنجليزية
    digit_map = str.maketrans(
        "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
        "01234567890123456789"
    )

    phone = phone.translate(digit_map)

    # السماح بالمسافات والشرطات والأقواس فقط كفواصل
    phone = re.sub(r"[\s\-()]", "", phone)

    # تحويل الصيغة الدولية إلى المحلية
    if phone.startswith("+9647"):
        phone = "0" + phone[4:]

    elif phone.startswith("009647"):
        phone = "0" + phone[5:]

    # التحقق من رقم موبايل عراقي
    if re.fullmatch(r"07[0-9]{9}", phone):
        return phone

    return None


# =========================
# تنظيف السلة
# =========================

def get_valid_cart(request):
    cart = request.session.get("cart", {})

    if not isinstance(cart, dict):
        cart = {}

    valid_cart = {}

    for product_id, quantity in cart.items():

        try:
            product_id = str(int(product_id))
        except (ValueError, TypeError):
            continue

        if (
            isinstance(quantity, int)
            and not isinstance(quantity, bool)
            and quantity > 0
        ):
            valid_cart[product_id] = quantity

    return valid_cart


# =========================
# حساب عدد المنتجات في السلة
# =========================

def get_cart_count(request):
    cart = get_valid_cart(request)

    return sum(cart.values())


# =========================
# الصفحة الرئيسية
# =========================

def home(request):
    collections = Collection.objects.filter(is_active=True)

    return render(request, "home.html", {
        "collections": collections,
        "cart_count": get_cart_count(request),
    })


# =========================
# صفحة القسم
# =========================

def collection_detail(request, slug):
    collection = get_object_or_404(
        Collection,
        slug=slug,
        is_active=True
    )

    products = collection.products.filter(is_active=True)

    return render(request, "store/category.html", {
        "collection": collection,
        "products": products,
        "cart_count": get_cart_count(request),
    })


# =========================
# إضافة منتج إلى السلة
# =========================

@require_POST
def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    cart = get_valid_cart(request)

    product_key = str(product.id)

    # لا نسمح بالشراء إذا لم يحدد صاحب المتجر الحد
    if product.max_order_quantity is None:
        request.session["cart_error"] = (
            "هذا المنتج غير متاح للطلب حالياً."
        )
        return redirect("cart_detail")

    current_quantity = cart.get(product_key, 0)

    # منع تجاوز الحد الأقصى
    if current_quantity >= product.max_order_quantity:
        request.session["cart_error"] = (
            f"الحد الأقصى لهذا المنتج هو "
            f"{product.max_order_quantity} قطعة."
        )

        return redirect("cart_detail")

    cart[product_key] = current_quantity + 1

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart_detail")


# =========================
# تعديل كمية المنتج في السلة
# =========================

@require_POST
def update_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    cart = get_valid_cart(request)

    product_key = str(product.id)

    try:
        quantity = int(request.POST.get("quantity", "0"))
    except (ValueError, TypeError):
        quantity = -1

    if quantity < 0:
        request.session["cart_error"] = "الكمية المدخلة غير صحيحة."
        return redirect("cart_detail")

    # حذف المنتج إذا أصبحت الكمية صفراً
    if quantity == 0:
        cart.pop(product_key, None)

    elif product.max_order_quantity is None:
        cart.pop(product_key, None)
        request.session["cart_error"] = (
            "هذا المنتج غير متاح للطلب حالياً."
        )

    elif quantity > product.max_order_quantity:
        cart[product_key] = product.max_order_quantity

        request.session["cart_error"] = (
            f"الحد الأقصى لهذا المنتج هو "
            f"{product.max_order_quantity} قطعة."
        )

    else:
        cart[product_key] = quantity

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart_detail")


# =========================
# صفحة السلة
# =========================

def cart_detail(request):

    cart = get_valid_cart(request)

    products = Product.objects.filter(
        id__in=cart.keys(),
        is_active=True
    )

    cart_items = []
    total = Decimal("0.000")

    updated_cart = {}
    cart_error = request.session.pop("cart_error", None)

    for product in products:

        product_key = str(product.id)
        quantity = cart.get(product_key, 0)

        if product.max_order_quantity is None:
            cart_error = (
                "أحد المنتجات في سلتك غير متاح للطلب حالياً."
            )
            continue

        # تصحيح الكمية إذا تغير الحد من لوحة الإدارة
        if quantity > product.max_order_quantity:
            quantity = product.max_order_quantity

            cart_error = (
                f"تم تعديل كمية {product.name} "
                f"لتصبح ضمن الحد المسموح."
            )

        if quantity < 1:
            continue

        updated_cart[product_key] = quantity

        subtotal = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

        total += subtotal

    request.session["cart"] = updated_cart
    request.session.modified = True

    return render(request, "store/cart.html", {
        "cart_items": cart_items,
        "total": total,
        "cart_count": get_cart_count(request),
        "cart_error": cart_error,
    })


# =========================
# إكمال الطلب
# =========================


# =========================
# إكمال الطلب
# =========================


# =========================
# إكمال الطلب
# =========================

def checkout(request):

    cart = get_valid_cart(request)

    if not cart:
        return redirect("cart_detail")

    products = list(
        Product.objects.filter(
            id__in=cart.keys(),
            is_active=True
        )
    )

    cart_items = []
    subtotal = Decimal("0.000")
    shipping_fee = Decimal("5000.000")
    error = None

    # التحقق من توفر جميع المنتجات
    if len(products) != len(cart):
        error = "أحد المنتجات لم يعد متاحاً. يرجى مراجعة السلة."

    # التحقق من الكميات وحساب المجموع
    for product in products:

        quantity = cart.get(str(product.id), 0)

        if product.max_order_quantity is None:
            error = (
                f"المنتج {product.name} غير متاح للطلب حالياً."
            )
            break

        if quantity < 1 or quantity > product.max_order_quantity:
            error = (
                f"الكمية المطلوبة من {product.name} "
                f"تتجاوز الحد المسموح."
            )
            break

        product_subtotal = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": product_subtotal,
        })

        subtotal += product_subtotal

    total = subtotal + shipping_fee

    # معالجة إرسال الطلب
    if request.method == "POST" and error is None:

        customer_name = request.POST.get(
            "customer_name", ""
        ).strip()

        phone_input = request.POST.get(
            "phone", ""
        ).strip()

        city = request.POST.get(
            "city", ""
        ).strip()

        address = request.POST.get(
            "address", ""
        ).strip()

        payment = request.POST.get("payment", "")

        phone = normalize_iraqi_phone(phone_input)

        # التحقق من المعلومات
        if not all([
            customer_name,
            phone_input,
            city,
            address
        ]):
            error = "يرجى ملء جميع معلومات التوصيل."

        elif len(customer_name) > 200:
            error = "اسم الزبون أطول من المسموح."

        elif len(phone_input) > 30:
            error = "رقم الهاتف أطول من المسموح."

        elif phone is None:
            error = (
                "يرجى إدخال رقم موبايل عراقي صحيح، "
                "مثل 07XXXXXXXXX."
            )

        elif len(city) > 100:
            error = "اسم المحافظة طويل جداً."

        elif len(address) > 2000:
            error = "العنوان التفصيلي طويل جداً."

        elif payment != "cod":
            error = "طريقة الدفع المختارة غير مدعومة."

        else:

            with transaction.atomic():

                # إعادة قراءة المنتجات قبل حفظ الطلب
                fresh_products = list(
                    Product.objects.select_for_update().filter(
                        id__in=cart.keys(),
                        is_active=True
                    )
                )

                if len(fresh_products) != len(cart):
                    error = (
                        "أحد المنتجات لم يعد متاحاً. "
                        "يرجى مراجعة السلة."
                    )

                else:

                    fresh_items = []
                    fresh_subtotal = Decimal("0.000")

                    for product in fresh_products:

                        quantity = cart.get(str(product.id), 0)

                        if (
                            product.max_order_quantity is None
                            or quantity < 1
                            or quantity > product.max_order_quantity
                        ):
                            error = (
                                f"الكمية المطلوبة من "
                                f"{product.name} غير مسموحة."
                            )
                            break

                        fresh_items.append({
                            "product": product,
                            "quantity": quantity,
                        })

                        fresh_subtotal += (
                            product.price * quantity
                        )

                    if error is None:

                        fresh_total = (
                            fresh_subtotal + shipping_fee
                        )

                        # إنشاء الطلب
                        order = Order.objects.create(
                            customer_name=customer_name,
                            phone=phone,
                            city=city,
                            address=address,
                            payment_method="cod",
                            shipping_fee=shipping_fee,
                            total=fresh_total,
                        )

                        # حفظ تفاصيل المنتجات
                        for item in fresh_items:

                            product = item["product"]

                            OrderItem.objects.create(
                                order=order,
                                product=product,
                                product_name=product.name,
                                price=product.price,
                                quantity=item["quantity"],
                            )

            if error is None:

                # تفريغ السلة بعد نجاح إنشاء الطلب
                request.session["cart"] = {}
                request.session.modified = True

                return redirect(
                    "checkout_success",
                    tracking_code=order.tracking_code
                )

    return render(request, "store/checkout.html", {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "shipping_fee": shipping_fee,
        "total": total,
        "error": error,
        "cart_count": get_cart_count(request),
    })


# =========================
# تتبع الطلب
# =========================

def track_order(request, tracking_code):

    order = get_object_or_404(
        Order,
        tracking_code=tracking_code
    )

    tracking_items = []
    subtotal = Decimal("0.000")

    for item in order.items.all():

        item_subtotal = item.price * item.quantity

        tracking_items.append({
            "item": item,
            "subtotal": item_subtotal,
        })

        subtotal += item_subtotal

    return render(request, "store/track_order.html", {
        "order": order,
        "tracking_items": tracking_items,
        "subtotal": subtotal,
    })


# =========================
# صفحة نجاح الطلب
# =========================

def checkout_success(request, tracking_code):

    order = get_object_or_404(
        Order,
        tracking_code=tracking_code
    )

    return render(
        request,
        "store/checkout_success.html",
        {
            "order": order,
        }
    )


# =========================
# البحث عن طلب مع الحماية التلقائية
# =========================

def track_search(request):

    if request.method == "GET":
        return render(request, "store/track_search.html")

    ip_address = request.META.get("REMOTE_ADDR")

    cache_key = f"track_search_attempts_{ip_address}"

    tracking_code = request.POST.get(
        "tracking_code", ""
    ).strip()

    order_id = request.POST.get(
        "order_id", ""
    ).strip()

    phone_input = request.POST.get(
        "phone", ""
    ).strip()

    error = None

    # الطريقة الأولى: رمز التتبع
    if tracking_code:

        try:
            tracking_uuid = uuid.UUID(tracking_code)

            order = Order.objects.filter(
                tracking_code=tracking_uuid
            ).first()

            if order:
                cache.delete(cache_key)

                return redirect(
                    "track_order",
                    tracking_code=order.tracking_code
                )

        except (ValueError, AttributeError):
            pass

        error = "رمز التتبع غير صحيح أو لم نعثر على الطلب."

    # الطريقة الثانية: رقم الطلب مع رقم الهاتف
    elif order_id and phone_input:

        normalized_phone = normalize_iraqi_phone(phone_input)

        try:
            order_number = int(order_id)

            if order_number > 0 and normalized_phone:

                order = Order.objects.filter(
                    id=order_number,
                    phone=normalized_phone
                ).first()

                if order:
                    cache.delete(cache_key)

                    return redirect(
                        "track_order",
                        tracking_code=order.tracking_code
                    )

        except (ValueError, TypeError):
            pass

        error = "لم نعثر على طلب مطابق للمعلومات المدخلة."

    else:
        error = "يرجى إدخال المعلومات المطلوبة للبحث."

    # تسجيل المحاولة الفاشلة
    if ip_address:

        if cache.add(cache_key, 1, timeout=900):
            attempts = 1

        else:
            try:
                attempts = cache.incr(cache_key)

            except ValueError:
                cache.set(cache_key, 1, timeout=900)
                attempts = 1

        # عند الوصول إلى 10 محاولات
        if attempts >= 10:

            blocked_until = timezone.now() + timedelta(minutes=30)

            BlockedIP.objects.update_or_create(
                ip_address=ip_address,
                defaults={
                    "reason": "تجاوز عدد محاولات البحث عن الطلبات",
                    "blocked_until": blocked_until,
                }
            )

            return render(request, "store/track_search.html", {
                "error": (
                    "تم تقييد الوصول مؤقتاً بسبب تكرار "
                    "محاولات البحث. يرجى المحاولة لاحقاً."
                )
            })

    return render(request, "store/track_search.html", {
        "error": error,
    })
