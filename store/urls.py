
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path(
        "collections/<slug:slug>/",
        views.collection_detail,
        name="collection_detail"
    ),

    # السلة
    path(
        "cart/",
        views.cart_detail,
        name="cart_detail"
    ),

    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    # تعديل كمية المنتج في السلة
    path(
        "cart/update/<int:product_id>/",
        views.update_cart,
        name="update_cart"
    ),

    # إكمال الطلب
    path(
        "checkout/",
        views.checkout,
        name="checkout"
    ),

    # تتبع الطلب
    path(
        "track/<uuid:tracking_code>/",
        views.track_order,
        name="track_order"
    ),

    # نجاح الطلب
    path(
        "order-success/<uuid:tracking_code>/",
        views.checkout_success,
        name="checkout_success"
    ),

    # البحث عن الطلب
    path(
        "track/",
        views.track_search,
        name="track_search"
    ),
]
