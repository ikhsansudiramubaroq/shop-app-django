# Import model Cart dan CartItem dari file models.py
from .models import Cart, CartItem

# Fungsi ini akan dijalankan sebagai context processor untuk menambahkan data keranjang ke semua template
def cart_context(request):
    cart_items = []         # Inisialisasi list kosong untuk item keranjang
    total_harga = 0         # Inisialisasi total harga keranjang
    subtotal_harga = 0      # Inisialisasi subtotal (opsional, meskipun tidak digunakan di return)

    # Mengecek apakah user sudah login atau belum
    if request.user.is_authenticated:
        # Ambil objek Cart milik user yang sedang login
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            # Ambil semua item di dalam Cart tersebut
            cart_items = CartItem.objects.filter(cart=cart)
            # Hitung total harga dari semua item (harga produk * jumlah)
            total_harga = sum(item.produk.harga * item.qty for item in cart_items)
            # Subtotal sama seperti total_harga (bisa dimodifikasi untuk diskon/pajak jika perlu)
            # subtotal_harga = sum(item.produk.harga * item.qty for item in cart_items)

    # Return dictionary yang bisa diakses di semua template, misalnya {{ cart_items }} dan {{ total_harga }}
    return {'cart_items': cart_items, 'total_harga': total_harga}
