from django.contrib import admin
from .models import Order, OrderItem, OrderTracking

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('produk', 'qty', 'harga_satuan', 'subtotal')

class OrderTrackingInline(admin.TabularInline):
    model = OrderTracking
    extra = 0
    readonly_fields = ('status', 'updated_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('kode_invoice', 'user', 'total_bayar', 'status_pembayaran', 'created_at','snap_token')
    list_filter = ('status_pembayaran', 'created_at')
    search_fields = ('kode_invoice', 'user__email')
    inlines = [OrderItemInline, OrderTrackingInline]
    readonly_fields = ('snap_token', 'midtrans_transaction_id', 'payment_type', 'bank', 'va_number', 'created_at')

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'produk', 'qty', 'harga_satuan', 'subtotal')
    search_fields = ('produk__nama',)

@admin.register(OrderTracking)
class OrderTrackingAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'updated_at')
    list_filter = ('status',)
