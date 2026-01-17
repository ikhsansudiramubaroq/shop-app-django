"""
URL configuration for toko project.

The `urlpatterns` list routes URLs to views. Untuk lebih jelasnya, lihat dokumentasi resmi:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/

Contoh:
Function views:
    1. Import view: from my_app import views
    2. Tambahkan URL ke urlpatterns: path('', views.home, name='home')

Class-based views:
    1. Import view: from other_app.views import Home
    2. Tambahkan URL ke urlpatterns: path('', Home.as_view(), name='home')

Menggunakan URLconf lain:
    1. Import include(): from django.urls import include, path
    2. Tambahkan URL ke urlpatterns: path('blog/', include('blog.urls'))
"""

from django.contrib import admin  # Import admin Django untuk akses panel admin
from django.urls import path, include  # Import path dan include untuk routing URL
from django.conf.urls.static import static  # Import static untuk mengelola file media saat debug mode aktif
from django.conf import settings  # Import settings untuk membaca konfigurasi proyek

urlpatterns = [
    # URL untuk mengakses halaman admin Django
    path('admin/', admin.site.urls),

    # URL utama (homepage) yang akan menampilkan daftar produk, dikelola dalam aplikasi 'home'
    path('', include('home.urls')),  

    # URL untuk dashboard admin atau pemilik toko, dikelola dalam aplikasi 'dashboard'
    path('dashboard/', include('dashboard.urls')),

    # URL untuk manajemen produk, dikelola dalam aplikasi 'produk'
    path('produk/', include('produk.urls')),

    # URL untuk manajemen akun pengguna, menggunakan namespace 'akun'
    path('akun/', include('akun.urls', namespace="akun")),

    # URL untuk keranjang belanja, menggunakan namespace 'cart'
    path('cart/', include('cart.urls', namespace="cart")),

    # URL untuk manajemen pesanan, menggunakan namespace 'order'
    path('order/', include('order.urls', namespace="order")),
]

# Jika proyek berjalan dalam mode DEBUG, atur agar file media bisa diakses dari browser
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
