from django.shortcuts import render, get_object_or_404, redirect
from produk.models import Produk, Kategori, Ulasan  # Import model Produk, Kategori, dan Ulasan
from akun.models import Profile  # Import Profile dari app akun
from order.models import Order, OrderItem  # Import Order dan OrderItem dari app order
from .forms import ProfileForm
from django.contrib import messages
import requests
from django.http import JsonResponse
from django.conf import settings


# Fungsi untuk menampilkan daftar produk di halaman utama
def daftar_produk(request):
    kategori = request.GET.get('kategori')  # Mengambil parameter kategori dari URL jika ada
    produk_list = Produk.objects.all().order_by('-id')  # Mengambil semua produk, diurutkan dari yang terbaru
    kategori_list = Kategori.objects.all()  # Mengambil semua kategori untuk ditampilkan di filter

    if kategori:  
        # Jika ada filter kategori, tampilkan hanya produk dari kategori tersebut (case insensitive)
        produk_list = produk_list.filter(kategori__nama__iexact=kategori)
    
    # Render halaman home/index.html dengan daftar produk dan kategori
    return render(request, 'home/index.html', {'produk_list': produk_list, 'kategori_list': kategori_list})

def user_info(request):
    """Fungsi untuk menampilkan dan mengupdate informasi user yang login"""

    # Jika user belum login, arahkan ke halaman login
    if not request.user.is_authenticated:
        return redirect('akun:login')

    # Ambil profil user dari database, jika tidak ada maka buat profil baru
    user_profile, created = Profile.objects.get_or_create(user=request.user)
    
    # Jika user mengirimkan form (klik tombol submit)
    if request.method == 'POST':
        # Ambil data yang dikirimkan user dan update profil yang sudah ada
        form = ProfileForm(request.POST, request.FILES, instance=user_profile)
        
        # Validasi form, jika valid maka simpan data ke database
        if form.is_valid():
            form.save()  # Simpan data
            messages.success(request, "Profil berhasil diperbarui!")  # Tampilkan pesan sukses
            return redirect('home:user_info')  # Redirect kembali ke halaman profil
    
    else:
        # Jika tidak ada data POST, maka tampilkan form dengan data user yang sudah ada
        form = ProfileForm(instance=user_profile)

    # Kirim data ke template untuk ditampilkan
    context = {
        'user_profile': user_profile,  # Data profil user
        'form': form,  # Form untuk update profil
    }
    return render(request, 'home/user_profile.html', context)  # Render template dengan data

def user_orders(request):
    """Fungsi untuk menampilkan pesanan user yang login"""
    if not request.user.is_authenticated:
        return redirect('akun:login')

    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'home/user_orders.html', {'user_orders': user_orders})

def get_provinces(request):
    headers = {"key": settings.RAJAONGKIR_API_KEY}
    try:
        response = requests.get("https://api.rajaongkir.com/api/province", headers=headers)
        response.raise_for_status()
        data = response.json()
        if 'rajaongkir' in data and 'results' in data['rajaongkir']:
            return JsonResponse(data['rajaongkir']['results'], safe=False)
        else:
            print("Unexpected API response:", data)
            return JsonResponse([], safe=False)
    except Exception as e:
        print("Error get_provinces:", e)
        if hasattr(e, 'response') and e.response:
            print("Response status:", e.response.status_code)
            print("Response text:", e.response.text)
        return JsonResponse([], safe=False)

def get_cities(request, province_id):
    headers = {"key": settings.RAJAONGKIR_API_KEY}
    try:
        response = requests.get(f"https://api.rajaongkir.com/api/city?province={province_id}", headers=headers)
        response.raise_for_status()
        data = response.json()
        return JsonResponse(data['rajaongkir']['results'], safe=False)
    except Exception as e:
        print("Error get_cities:", e)
        if hasattr(e, 'response') and e.response:
            print("Response status:", e.response.status_code)
            print("Response text:", e.response.text)
        return JsonResponse([], safe=False)

def order_detail(request, order_id):
    """API view to return order details as JSON"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = OrderItem.objects.filter(order=order)

    data = {
        'id': order.id,
        'kode_invoice': order.kode_invoice,
        'total_harga': float(order.total_harga),
        'total_ongkir': float(order.total_ongkir),
        'total_bayar': float(order.total_bayar),
        'status_pembayaran': order.status_pembayaran,
        'status_pembayaran_display': order.get_status_pembayaran_display(),
        'created_at': order.created_at.strftime('%d %b %Y %H:%M'),
        'payment_type': order.payment_type,
        'bank': order.bank,
        'va_number': order.va_number,
        'midtrans_transaction_id': order.midtrans_transaction_id,
        'snap_token': order.snap_token,
        'items': [
            {
                'produk_nama': item.produk.nama,
                'qty': item.qty,
                'harga_satuan': float(item.harga_satuan),
                'subtotal': float(item.subtotal),
            }
            for item in order_items
        ]
    }
    return JsonResponse(data)



