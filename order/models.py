from django.db import models
from django.conf import settings
from produk.models import Produk
from akun.models import Profile
from django.utils import timezone  # Pastikan ini diimpor
import uuid
# Tambahkan import ini kalau belum
from django.utils.crypto import get_random_string

# 🛒 Model Order (Pesanan utama)
class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    profile = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True)
    total_harga = models.DecimalField(max_digits=10, decimal_places=2)
    total_ongkir = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_bayar = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    # 🔒 Midtrans Integration Fields
    kode_invoice = models.CharField(max_length=100, unique=True, blank=True)  # Unik, digunakan oleh Midtrans sebagai order_id
    snap_token = models.CharField(max_length=200, blank=True, null=True)
    midtrans_transaction_id = models.CharField(max_length=100, blank=True, null=True)
    payment_type = models.CharField(max_length=50, blank=True, null=True)
    bank = models.CharField(max_length=50, blank=True, null=True)
    va_number = models.CharField(max_length=50, blank=True, null=True)

    STATUS_PEMBAYARAN = [
        ('unpaid', 'Belum Dibayar'),
        ('pending', 'Menunggu Pembayaran'),
        ('paid', 'Sudah Dibayar'),
        ('cancelled', 'Dibatalkan'),
        ('expire', 'Kedaluwarsa'),
    ]
    status_pembayaran = models.CharField(
        max_length=20,
        choices=STATUS_PEMBAYARAN,
        default='unpaid'
    )

    def save(self, *args, **kwargs):
        self.total_bayar = self.total_harga + self.total_ongkir

        if not self.kode_invoice:
            self.kode_invoice = f"INV-{get_random_string(8).upper()}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.kode_invoice} oleh {self.user.email}"



class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    produk = models.ForeignKey(Produk, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField()
    harga_satuan = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Simpan harga saat order dibuat
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0)  # Harga x qty

    def save(self, *args, **kwargs):
        """Subtotal dihitung otomatis"""
        self.subtotal = self.harga_satuan * self.qty
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.qty}x {self.produk.nama} dalam Order {self.order.id}"

# 📌 Model OrderTracking (Tracking Status Pesanan)
class OrderTracking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)  # ID unik otomatis
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="tracking")  # Relasi ke Order
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')  # Pilihan status
    updated_at = models.DateTimeField(auto_now=True)  # Tanggal update otomatis

    def __str__(self):
        return f"Tracking {self.order.id} - {self.status}"
