from django.urls import path
from .views import add_to_cart, cart_detail, remove_from_cart, update_cart

app_name = "cart"

urlpatterns = [
    path("", cart_detail, name="cart_detail"),  # Tampilkan keranjang
    path("add/<int:produk_id>/", add_to_cart, name="add_to_cart"),  # Tambah ke keranjang
    path("remove/<int:produk_id>/", remove_from_cart, name="remove_from_cart"),  # Hapus dari keranjang
    path("update/<int:produk_id>/<int:qty>/", update_cart, name="update_cart"),  # Update qty keranjang
]

