
from django.db import models
from django.core.validators import MinValueValidator
import uuid


# =========================
# الأقسام
# =========================

class Collection(models.Model):
    name = models.CharField(
        max_length=150,
        verbose_name="اسم القسم"
    )

    slug = models.SlugField(
        max_length=160,
        unique=True,
        verbose_name="رابط القسم"
    )

    description = models.TextField(
        blank=True,
        verbose_name="وصف القسم"
    )

    banner = models.ImageField(
        upload_to="collections/banners/",
        verbose_name="صورة البنر"
    )

    image = models.ImageField(
        upload_to="collections/",
        verbose_name="صورة القسم"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="قسم فعال"
    )

    class Meta:
        verbose_name = "قسم"
        verbose_name_plural = "الأقسام"

    def __str__(self):
        return self.name


# =========================
# المنتجات
# =========================

class Product(models.Model):
    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="القسم"
    )

    name = models.CharField(
        max_length=200,
        verbose_name="اسم المنتج"
    )

    slug = models.SlugField(
        max_length=220,
        unique=True
    )

    description = models.TextField(
        blank=True,
        verbose_name="وصف المنتج"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        verbose_name="السعر"
    )

    max_order_quantity = models.PositiveIntegerField(
        null=True,
        blank=False,
        validators=[MinValueValidator(1)],
        verbose_name="الحد الأقصى للطلب"
    )

    image = models.ImageField(
        upload_to="products/",
        verbose_name="صورة المنتج"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="منتج فعال"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "منتج"
        verbose_name_plural = "المنتجات"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


# =========================
# الطلبات
# =========================

class Order(models.Model):

    STATUS_CHOICES = [
        ("pending", "قيد الانتظار"),
        ("confirmed", "تم التأكيد"),
        ("preparing", "قيد التجهيز"),
        ("shipped", "تم الشحن"),
        ("delivered", "تم التوصيل"),
        ("cancelled", "ملغي"),
    ]

    customer_name = models.CharField(
        max_length=200,
        verbose_name="اسم الزبون"
    )

    phone = models.CharField(
        max_length=30,
        verbose_name="رقم الهاتف"
    )

    city = models.CharField(
        max_length=100,
        verbose_name="المحافظة"
    )

    address = models.TextField(
        verbose_name="العنوان التفصيلي"
    )

    payment_method = models.CharField(
        max_length=30,
        default="cod",
        verbose_name="طريقة الدفع"
    )

    total = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        verbose_name="المجموع الكلي"
    )

    shipping_fee = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        default=5000,
        verbose_name="أجور التوصيل"
    )

    tracking_code = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="رمز التتبع"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        verbose_name="حالة الطلب"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ الطلب"
    )

    class Meta:
        verbose_name = "طلب"
        verbose_name_plural = "الطلبات"
        ordering = ["-created_at"]

    def __str__(self):
        return f"طلب #{self.pk} - {self.customer_name}"


# =========================
# تفاصيل المنتجات داخل الطلب
# =========================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="الطلب"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="المنتج"
    )

    product_name = models.CharField(
        max_length=200,
        verbose_name="اسم المنتج وقت الطلب"
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        verbose_name="السعر وقت الطلب"
    )

    quantity = models.PositiveIntegerField(
        verbose_name="الكمية"
    )

    class Meta:
        verbose_name = "منتج ضمن الطلب"
        verbose_name_plural = "تفاصيل الطلبات"

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"


# =========================
# عناوين IP المحظورة
# =========================

class BlockedIP(models.Model):

    ip_address = models.GenericIPAddressField(
        unique=True,
        verbose_name="عنوان IP"
    )

    reason = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="سبب الحظر"
    )

    blocked_until = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="تاريخ انتهاء الحظر"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ إضافة الحظر"
    )

    class Meta:
        verbose_name = "عنوان IP محظور"
        verbose_name_plural = "عناوين IP المحظورة"

    def __str__(self):
        return self.ip_address
