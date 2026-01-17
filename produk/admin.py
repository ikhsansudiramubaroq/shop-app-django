from django.contrib import admin
from .models import Produk,Kategori, Ulasan  # Import model Produk

# Register your models here.
admin.site.register(Produk)  # Daftarkan model ke admin Django
admin.site.register(Kategori)  # Daftarkan model ke admin Django
admin.site.register(Ulasan)  # Daftarkan model ke admin Django

