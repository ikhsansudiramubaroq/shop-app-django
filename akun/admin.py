from django.contrib import admin  # Import modul admin bawaan Django untuk mengelola model di panel admin
from django.contrib.auth.admin import UserAdmin  # Import UserAdmin untuk meng-custom tampilan admin user
from .models import User, Profile  # Import model User dan Profile dari aplikasi lokal

# Customisasi tampilan model User di Django Admin
class CustomUserAdmin(UserAdmin):
    # Menampilkan kolom tertentu di daftar user pada panel admin
    list_display = ('email', 'full_name', 'phone', 'role', 'is_active', 'is_staff')
    
    # Menambahkan fitur pencarian berdasarkan email dan nama lengkap
    search_fields = ('email', 'full_name')
    
    # Mengatur urutan daftar user berdasarkan email
    ordering = ('email',)
    
    # Mengatur tampilan detail user di halaman edit
    fieldsets = (
        (None, {'fields': ('email', 'password')}),  # Bagian utama berisi email dan password
        ('Personal Info', {'fields': ('full_name', 'phone')}),  # Bagian informasi pribadi
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),  # Hak akses user
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),  # Informasi tanggal login dan tanggal dibuat
    )

    # Konfigurasi tampilan saat menambahkan user baru
    add_fieldsets = (
        (None, {
            'classes': ('wide',),  # Menambahkan kelas CSS "wide" untuk tampilan lebih lebar
            'fields': ('email', 'full_name', 'phone', 'role', 'password1', 'password2')},  # Field yang ditampilkan saat menambah user baru
        ),
    )

    # Mengatur tampilan checkbox untuk hak akses user di admin
    filter_horizontal = ('groups', 'user_permissions')

    # Membuat field "date_joined" hanya bisa dibaca, tidak bisa diedit di admin
    readonly_fields = ('date_joined',)

# Mendaftarkan model User dengan konfigurasi CustomUserAdmin ke Django Admin
admin.site.register(User, CustomUserAdmin)

# Customisasi tampilan model Profile di Django Admin
class ProfileAdmin(admin.ModelAdmin):
    # Menampilkan kolom tertentu di daftar profile
    list_display = ('user', 'city', 'province', 'city_id','zip_code')

    # Menambahkan fitur pencarian berdasarkan email user, kota, dan provinsi
    search_fields = ('user__email', 'city', 'province')

# Mendaftarkan model Profile dengan konfigurasi ProfileAdmin ke Django Admin
admin.site.register(Profile, ProfileAdmin)
