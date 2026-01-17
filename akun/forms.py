from django import forms  # Import modul forms dari Django untuk membuat form kustom
from django.contrib.auth.forms import UserCreationForm  # Import UserCreationForm bawaan Django untuk registrasi
from .models import User, Profile  # Import model User dan Profile dari aplikasi lokal
from django.contrib.auth.forms import AuthenticationForm  # Import AuthenticationForm untuk form login

class RegisterForm(UserCreationForm):  # Membuat form registrasi user yang mewarisi fungsi dari UserCreationForm
    # Field email dengan input bertipe email, ditambah atribut CSS dan placeholder untuk UI
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Email'})
    )
    # Field password pertama (input password), dengan styling dan placeholder
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Password'})
    )
    # Field password kedua (konfirmasi password), dengan styling dan placeholder
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Konfirmasi Password'})
    )
    # Field untuk nama lengkap pengguna, maksimum 100 karakter
    full_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Nama Lengkap'})
    )
    # Field untuk nomor telepon pengguna, maksimum 15 karakter
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Nomor Telepon'})
    )
    class Meta:
        model = User  # Menentukan bahwa form ini akan berhubungan dengan model User (Custom User)
        fields = ['email', 'password1', 'password2', 'full_name', 'phone']  # Menentukan field yang akan ditampilkan di form registrasi


class LoginForm(AuthenticationForm):  # Membuat form login dengan mewarisi dari AuthenticationForm
    # Override field username menjadi email, karena sistem login menggunakan email
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Email'}),
        label="Email"
    )
    # Field password dengan input bertipe password dan styling Bootstrap
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan Password'}),
        label="Password"
    )



