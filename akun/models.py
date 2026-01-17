from django.contrib.auth.models import AbstractUser, BaseUserManager  # Import model bawaan Django untuk manajemen user
from django.db import models  # Import modul models untuk mendefinisikan model database

# Custom User Manager untuk menangani pembuatan user dan superuser
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """Membuat user dengan email sebagai username"""
        if not email:
            raise ValueError('User harus memiliki alamat email')  # Validasi email harus diisi
        email = self.normalize_email(email)  # Normalisasi email agar selalu dalam format standar
        user = self.model(email=email, **extra_fields)  # Membuat instance user
        user.set_password(password)  # Mengenkripsi password sebelum disimpan
        user.save(using=self._db)  # Simpan user ke database
        return user
        
    def create_superuser(self, email, password=None, **extra_fields):
        """Membuat superuser dengan hak akses penuh"""
        extra_fields.setdefault('is_staff', True)  # Set agar user ini menjadi staff
        extra_fields.setdefault('is_superuser', True)  # Set agar user ini menjadi superuser
        return self.create_user(email, password, **extra_fields)  # Panggil method create_user

# Model User kustom, menggantikan model user bawaan Django
class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin_toko', 'Admin Toko'),
        ('customer', 'Customer'),
        ('pemilik', 'Pemilik'),
    ]

    email = models.EmailField(unique=True)  # Menggunakan email sebagai unique identifier
    full_name = models.CharField(max_length=150, blank=True, null=True)  # Nama lengkap user
    phone = models.CharField(max_length=15, blank=True, null=True)  # Nomor telepon user
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')  # Peran user dalam sistem
    date_joined = models.DateTimeField(auto_now_add=True)  # Waktu user bergabung

    username = None  # Menghapus username karena kita hanya menggunakan email sebagai identitas login
    USERNAME_FIELD = 'email'  # Menggunakan email sebagai username
    REQUIRED_FIELDS = []  # Tidak ada field tambahan yang wajib diisi saat membuat user

    objects = UserManager()  # Menggunakan UserManager yang sudah dikustomisasi

# Model Profile yang berhubungan satu-satu dengan User
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # Setiap user memiliki satu profil
    photo = models.ImageField(upload_to='media/gambar/', blank=True, null=True)  # Foto profil user
    address = models.TextField(blank=True, null=True)  # Alamat user
    city = models.CharField(max_length=100, blank=True, null=True)  # Kota user
    city_id = models.CharField(max_length=10, blank=True, null=True)  # Id Kota Rajaongkir
    province = models.CharField(max_length=100, blank=True, null=True)  # Provinsi user
    zip_code = models.CharField(max_length=10, blank=True, null=True)  # Kode pos user

    def __str__(self):
        return f'Profile of {self.user.email}'  # String representasi dari objek Profile
