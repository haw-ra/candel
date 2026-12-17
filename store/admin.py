
from django.contrib import admin
from .models import (
    Collection,
    Product,
    Order,
    OrderItem,
    BlockedIP,
)


# =========================
# إدارة الأقسام
# =========================

@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


# =========================
# إدارة المنتجات
# =========================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "price",
        "max_order_quantity",
        "collection",
        "is_active",
    )

    list_filter = ("collection", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


# =========================
# تفاصيل المنتجات داخل الطلب
# =========================

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False

    readonly_fields = (
        "product",
        "product_name",
        "price",
        "quantity",
    )

    def has_add_permission(self, request, obj=None):
        return False


# =========================
# إدارة الطلبات
# =========================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer_name",
        "phone",
        "city",
        "total",
        "payment_method",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "city",
        "created_at",
    )

    search_fields = (
        "customer_name",
        "phone",
        "address",
    )

    readonly_fields = (
        "created_at",
        "tracking_code",
    )

    list_editable = ("status",)
    inlines = (OrderItemInline,)
    date_hierarchy = "created_at"


# =========================
# إدارة عناوين IP المحظورة
# =========================

@admin.register(BlockedIP)
class BlockedIPAdmin(admin.ModelAdmin):
    list_display = (
        "ip_address",
        "reason",
        "blocked_until",
        "created_at",
    )

    search_fields = ("ip_address", "reason")
    list_filter = ("blocked_until", "created_at")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
