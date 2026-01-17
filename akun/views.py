from django.shortcuts import render, redirect  # Untuk render template & redirect ke URL lain
from django.contrib.auth import login, authenticate, logout  # Fungsi bawaan Django untuk login/logout/auth
from .forms import RegisterForm, LoginForm  # Import form registrasi & login yang sudah dibuat
from .models import User, Profile  # Model user kustom dan profile
from django.contrib import messages  # Untuk menampilkan pesan (error, info, success)
from django.contrib.auth.decorators import login_required  # Untuk membatasi akses ke view tertentu
import requests  # Jika nanti kamu pakai API
from django.http import JsonResponse  # Untuk respon JSON jika dibutuhkan

# ======================================
# REGISTER VIEW
# ======================================
def register_view(request):
    # Jika form dikirim dengan metode POST
    # proses ketika user submit form registrasi
    if request.method == "POST":
        form = RegisterForm(request.POST)  # Ambil data dari POST dan masukkan ke form
        if form.is_valid():  # Validasi form
            email = form.cleaned_data.get('email')  # Ambil email dari form
            # Cek apakah email sudah terdaftar
            if User.objects.filter(email=email).exists():
                messages.error(request, "Email sudah terdaftar. Silakan gunakan email lain.")
            else:
                user = form.save(commit=False)  # Simpan user tanpa commit ke database dulu
                user.role = "customer"  # Set default role menjadi customer
                user.save()  # Simpan user ke database
                Profile.objects.create(user=user)  # Buat profil kosong untuk user
                messages.success(request, "Registrasi berhasil! Silakan login.")  # Pesan sukses
                return redirect("akun:login")  # Arahkan ke halaman login
        else:
            # Tampilkan error jika form tidak valid
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    # proses menampilkan form registrasi karena user belum submit form
    else:
        form = RegisterForm()  # Jika metode bukan POST, tampilkan form kosong

    return render(request, "akun/register.html", {"form": form})  # Render halaman register

# ======================================
# LOGIN VIEW
# ======================================
def login_view(request):
    form = LoginForm(data=request.POST or None)  # Ambil data dari POST jika ada

    # Jika form dikirim via POST
    if request.method == "POST":
        if form.is_valid():  # Validasi form
            email = form.cleaned_data["username"]  # Ambil email dari form (diakses via "username")
            password = form.cleaned_data["password"]  # Ambil password dari form
            user = authenticate(request, username=email, password=password)  # Coba autentikasi user

            if user is not None:
                login(request, user)  # Login user ke sistem
                request.session["role"] = user.role  # Simpan role user di session
                request.session.set_expiry(0)  # Session akan habis saat browser ditutup

                # Arahkan user ke halaman sesuai dengan rolenya
                if user.role == "customer":
                    return redirect("home:index")
                elif user.role == "admin_toko":
                    return redirect("dashboard")
                elif user.role == "pemilik":
                    return redirect("dashboard_pemilik")
            else:
                messages.error(request, "Email atau password salah.")  # Jika autentikasi gagal
        else:
            # Tampilkan semua pesan error dari form
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    # menampilkan form login jika metode bukan POST atau form tidak valid
    return render(request, "akun/login.html", {"form": form})  # Tampilkan halaman login

# ======================================
# LOGOUT VIEW
# ======================================
def logout_view(request):
    logout(request)  # Logout user dari sistem
    messages.success(request, "Anda telah logout.")  # Pesan sukses logout
    return redirect("akun:login")  # Arahkan ke halaman login
