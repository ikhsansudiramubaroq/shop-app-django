# Mengimpor modul yang diperlukan untuk model di Django
from django.db import models  # Modul untuk mendefinisikan model di Django
from django.conf import settings  # Modul untuk mengakses pengaturan aplikasi Django
from produk.models import Produk  # Mengimpor model Produk dari aplikasi 'produk'
from django.utils.timezone import now  # Mengimpor fungsi untuk mendapatkan waktu saat ini, namun tidak digunakan di sini

# Model Cart (Keranjang Belanja)
class Cart(models.Model):
    # Relasi OneToOne dengan model User (user hanya memiliki satu keranjang)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,  # Menggunakan model user yang sudah disesuaikan di settings
        on_delete=models.CASCADE,  # Ketika user dihapus, maka keranjang akan ikut terhapus
        related_name="cart"  # Nama relasi yang bisa digunakan untuk mengakses keranjang dari objek user
    )
    # Field untuk menyimpan tanggal dan waktu pembuatan keranjang
    created_at = models.DateTimeField(
        auto_now_add=True  # Mengisi field ini dengan waktu saat objek pertama kali dibuat
    )
    
    # Fungsi untuk mengembalikan representasi string dari objek Cart
    def __str__(self):
        return f"Cart milik {self.user.email} ditambahkan pada {self.created_at}"  # Menampilkan email user yang memiliki keranjang sebagai identitas

# Model CartItem (Item dalam Cart)
class CartItem(models.Model):
    # Relasi ke model Cart, setiap item akan terhubung ke satu keranjang
    cart = models.ForeignKey(
        Cart,  # Tabel Cart
        on_delete=models.CASCADE,  # Ketika Cart dihapus, maka semua item dalam Cart juga akan dihapus
        related_name="items"  # Nama relasi yang bisa digunakan untuk mengakses item dari objek cart
    )
    # Relasi ke model Produk, setiap item terhubung ke satu produk
    produk = models.ForeignKey(
        Produk,  # Tabel Produk
        on_delete=models.CASCADE  # Ketika Produk dihapus, maka item yang terhubung dengan produk tersebut akan dihapus
    )
    # Jumlah produk yang dimasukkan ke dalam keranjang pertama kali adalah dengan nilai qty default 1
    qty = models.PositiveIntegerField(
        default=1  # Default jumlah produk adalah 1 jika tidak diberikan nilai
    )

    # Property untuk menghitung subtotal harga untuk item ini (harga produk * jumlah)
    @property
    def subtotal(self):
        return self.produk.harga * self.qty  # Mengembalikan total harga untuk item ini berdasarkan jumlah

    # Fungsi untuk mengembalikan representasi string dari objek CartItem
    def __str__(self):
        return f"{self.qty}x {self.produk.nama} dalam Cart {self.cart.user.email}"  # Menampilkan jumlah produk dan nama produk dalam keranjang

    # Meta class untuk mendefinisikan aturan khusus
    class Meta:
        # Aturan untuk memastikan setiap produk dalam cart hanya bisa muncul sekali
        unique_together = ("cart", "produk")  # Mencegah duplikasi produk dalam satu keranjang
