from django.urls import path
from . import views

urlpatterns = [
    path('', views.daftar_produk, name='daftar_produk'),
    path('tambah/', views.tambah_produk, name='tambah_produk'),
    path('edit/<int:produk_id>/', views.edit_produk, name='edit_produk'),
    path('detail/<int:produk_id>/', views.detail_produk, name='detail_produk'),
    path('nonaktifkan/<int:produk_id>/', views.nonaktifkan_produk, name='nonaktifkan_produk'),
    path('aktifkan/<int:produk_id>/', views.aktifkan_produk, name='aktifkan_produk'),
    path("kategori/", views.daftar_kategori, name="daftar_kategori"),
    path("kategori/tambah/", views.tambah_kategori, name="tambah_kategori"),
    path("kategori/edit/<int:id>/", views.edit_kategori, name="edit_kategori"),
    path("kategori/hapus/<int:id>/", views.hapus_kategori, name="hapus_kategori"),
    path('ulasan/', views.daftar_ulasan, name='daftar_ulasan'),
    path('ulasan/edit/<int:ulasan_id>/', views.edit_ulasan, name='edit_ulasan'),
    path('produk/<int:produk_id>/tambah-ulasan/', views.tambah_ulasan, name='tambah_ulasan'),

]
