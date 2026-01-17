# Import berbagai modul dan model yang digunakan
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from cart.models import Cart
from akun.models import Profile
from .models import Order, OrderItem
from django.views.decorators.csrf import csrf_exempt
from .forms import CheckoutForm
from django.http import JsonResponse
from .utils import hitung_ongkir, get_provinces, get_cities
import json
from decimal import Decimal
import midtransclient
import uuid
import datetime

# View checkout - Digunakan saat user checkout barang di keranjang
@login_required   # User harus login untuk mengakses halaman ini
def checkout(request):
    # Coba ambil data profil user
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        # Jika profil belum dibuat, redirect ke halaman lengkapi profil
        messages.error(request, "Profil belum lengkap. Silakan lengkapi profil terlebih dahulu.")
        return redirect('home:user_info')

    # Coba ambil keranjang user
    try:
        cart = Cart.objects.get(user=request.user) # Ambil keranjang berdasarkan user yang login dari Field Cart model Cart
        cart_items = cart.items.all()   # Ambil semua cartitem pada field cartitem di model cart, menggunakan related names=items
    except Cart.DoesNotExist:
        # Jika tidak ada keranjang, redirect ke beranda
        messages.error(request, "Keranjang belanja Anda kosong.")
        return redirect('home:index')

    # Jika keranjang ada, tetapi tidak ada item di dalamnya
    if not cart_items:
        messages.error(request, "Keranjang belanja Anda kosong.")
        return redirect('home:index')

    # Hitung total harga semua item di keranjang
    total_harga = sum(item.produk.harga * item.qty for item in cart_items)

    # Hitung total berat semua item di keranjang
    total_berat = sum(item.produk.berat * item.qty for item in cart_items)

    # Hitung ongkos kirim berdasarkan city_id dari profil dan total berat, via utils.hitung_ongkir
    try:
        ongkir = hitung_ongkir(profile.city_id, total_berat)
    except Exception as e:
        messages.error(request, f"Gagal mendapatkan ongkos kirim: {str(e)}")
        return redirect('home:index')

    # Jika gagal mendapatkan ongkir
    if not ongkir:
        messages.error(request, "Gagal mendapatkan ongkos kirim. Silakan pilih kota terlebih dahulu.")
        return redirect('home:index')

    # Hitung total bayar = harga barang + ongkir
    total_bayar = total_harga + ongkir

    if request.method == 'POST':
        # Proses checkout jika method POST
        form = CheckoutForm(request.POST)
        
        # Update profile city_id if provided in POST data
        city_id = request.POST.get('city_id')
        if city_id and city_id != profile.city_id:
            profile.city_id = city_id
            # This would also need province and city name, but we'll rely on the AJAX update
            profile.save()
            # Recalculate shipping with new city_id
            try:
                ongkir = hitung_ongkir(profile.city_id, total_berat)
            except Exception as e:
                messages.error(request, f"Gagal mendapatkan ongkos kirim: {str(e)}")
                return redirect('home:index')
            if not ongkir:
                messages.error(request, "Gagal mendapatkan ongkos kirim. Silakan pilih kota terlebih dahulu.")
                return redirect('home:index')
            total_bayar = total_harga + ongkir
        
        if form.is_valid():
            # Buat order baru
            kode_invoice = f"INV-{datetime.datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8]}"
            order = Order.objects.create(
                user=request.user,
                profile=profile,
                total_harga=total_harga,
                total_ongkir=ongkir,
                total_bayar=total_bayar,
                kode_invoice=kode_invoice,
                status_pembayaran='pending'
            )
            
            # Salin item dari keranjang ke order
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    produk=item.produk,
                    qty=item.qty,
                    harga_satuan=item.produk.harga,
                    subtotal=item.produk.harga * item.qty
                )
            
            # Kosongkan keranjang
            cart.items.all().delete()
            
            # Redirect ke halaman pembayaran
            return redirect('order:payment', order_id=order.id)
    else:
        # Jika method GET (belum klik tombol Checkout), tampilkan form checkout
        form = CheckoutForm(initial={
            "profile": profile,          # Pre-fill data profile
            "total_harga": total_harga,   # Pre-fill total harga
            "total_ongkir": ongkir,       # Pre-fill ongkir
            "total_bayar": total_bayar    # Pre-fill total bayar
        })

    # Render halaman checkout (template: home/checkout.html)
    return render(request, "home/checkout.html", {
        "form": form,                    # Form checkout
        "cart_items": cart_items,         # Item-item di keranjang
        "total_harga": total_harga,       # Total harga item
        "total_ongkir": ongkir,           # Ongkos kirim
        "total_bayar": total_bayar,       # Total pembayaran
        "profile": profile,               # Data profile user
        "total_berat": total_berat,       # Total berat untuk pengiriman
        "midtrans_client_key": settings.MIDTRANS_CLIENT_KEY,  # Client key Midtrans untuk frontend
    })


@csrf_exempt
@login_required
def create_transaction(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("=== CREATE TRANSACTION DATA ===")
            print(data)
            user = request.user

            # Ambil profile user
            try:
                profile = Profile.objects.get(user=user)
            except Profile.DoesNotExist:
                return JsonResponse({'error': 'Profil belum lengkap'}, status=400)

            order_id = data.get('order_id')
            if order_id:
                # Use existing order
                try:
                    order = Order.objects.get(id=order_id, user=user)
                except Order.DoesNotExist:
                    return JsonResponse({'error': 'Order tidak ditemukan'}, status=404)

                # Pastikan order masih pending
                if order.status_pembayaran != 'pending':
                    return JsonResponse({'error': 'Order sudah dibayar atau tidak valid'}, status=400)

                # Ambil item order
                order_items = OrderItem.objects.filter(order=order)
                if not order_items.exists():
                    return JsonResponse({'error': 'Order item kosong'}, status=400)

                total_harga = sum(item.harga_satuan * item.qty for item in order_items)
                total_berat = sum(item.produk.berat * item.qty for item in order_items)
            else:
                # Create new order from cart
                cart = Cart.objects.get(user=user)
                cart_items = cart.items.all()

                if not cart_items:
                    return JsonResponse({'error': 'Keranjang kosong'}, status=400)

                total_harga = sum(item.produk.harga * item.qty for item in cart_items)
                total_berat = sum(item.produk.berat * item.qty for item in cart_items)

                # Buat Order
                kode_invoice = f"INV-{datetime.datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8]}"
                order = Order.objects.create(
                    user=user,
                    profile=profile,
                    total_harga=total_harga,
                    total_ongkir=0,  # Will be calculated
                    total_bayar=0,    # Will be calculated
                    kode_invoice=kode_invoice,
                    status_pembayaran='pending'
                )

                # Simpan item order
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        produk=item.produk,
                        qty=item.qty,
                        harga_satuan=item.produk.harga,
                        subtotal=item.produk.harga * item.qty
                    )

                order_items = OrderItem.objects.filter(order=order)

            # Hitung ongkir
            try:
                ongkir = hitung_ongkir(profile.city_id, total_berat)
            except Exception as e:
                return JsonResponse({'error': f'Gagal mendapatkan ongkos kirim: {str(e)}'}, status=400)
            if not ongkir:
                return JsonResponse({'error': 'Gagal mendapatkan ongkos kirim'}, status=400)

            total_bayar = total_harga + ongkir

            # Update order totals
            order.total_harga = total_harga
            order.total_ongkir = ongkir
            order.total_bayar = total_bayar
            order.save()

            # === Kirim ke Midtrans ===
            snap = midtransclient.Snap(
                is_production=False,
                server_key=settings.MIDTRANS_SERVER_KEY,
                client_key=settings.MIDTRANS_CLIENT_KEY
            )

            transaction = {
                "transaction_details": {
                    "order_id": order.kode_invoice,
                    "gross_amount": int(total_bayar),
                },
                "item_details": [
                    {
                        "id": str(item.produk.id),
                        "price": int(float(item.harga_satuan)),
                        "quantity": item.qty,
                        "name": item.produk.nama
                    }
                    for item in order_items
                ] + [
                    {
                        "id": "ongkir",
                        "price": int(ongkir),
                        "quantity": 1,
                        "name": "Shipping Cost"
                    }
                ],
                "customer_details": {
                    "first_name": user.full_name,
                    "last_name": "",
                    "email": user.email,
                    "phone": user.phone,
                    "address": profile.address,
                },
                "shipping_address": {
                    "first_name": user.full_name,
                    "last_name": "",
                    "phone": user.phone,
                    "address": profile.address,
                    "city": profile.city,
                    "postal_code": profile.zip_code
                }
            }
            try:
                snap_response = snap.create_transaction(transaction)
                print("=== MIDTRANS SNAP RESPONSE ===")
                print(json.dumps(snap_response, default=decimal_default, indent=2))
            except Exception as e:
                import traceback
                print("=== MIDTRANS ERROR ===")
                traceback.print_exc()
                return JsonResponse({'error': f'Gagal membuat transaksi Midtrans: {str(e)}'}, status=500)

            # Cek apakah token ada di respons dari Midtrans
            if 'token' not in snap_response:
                return JsonResponse({'error': 'Snap token tidak ditemukan dari Midtrans'}, status=400)

            order.snap_token = snap_response['token']
            order.save()

            if not order_id:
                # Kosongkan keranjang jika order baru
                cart.items.all().delete()

            return JsonResponse({'token': snap_response['token'], 'order_id': order.id})

        except Exception as e:
            import traceback
            print("=== ERROR ===")
            traceback.print_exc()  # Print full traceback for debugging
            print(str(e))  # Cetak error yang terjadi
            return JsonResponse({'error': 'Terjadi kesalahan. Cek log untuk detail.'}, status=500)


# Fungsi untuk mengonversi Decimal ke float
def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError("Type not serializable")

@csrf_exempt
def midtrans_notification(request):
    import json
    from .models import Order
    from order.utils import send_whatsapp_notif  # fungsi kirim notifikasi WA

    notification = json.loads(request.body)

    order_id = notification.get('order_id')
    transaction_status = notification.get('transaction_status')

    try:
        order = Order.objects.get(kode_invoice=order_id)

        if transaction_status in ['settlement', 'capture']:
            order.status_pembayaran = 'paid'
            order.save()

            # kirim notifikasi WA
            send_whatsapp_notif(order)

    except Order.DoesNotExist:
        pass

    return JsonResponse({'status': 'ok'})

def payment_success(request):
    """
    View untuk menangani callback sukses dari Midtrans.
    PENTING: Verifikasi status transaksi ke Midtrans API sebelum update status.
    """
    order_id = request.GET.get('order_id')
    print(f"=== PAYMENT SUCCESS CALLED ===")
    print(f"order_id: {order_id}")
    
    order = None
    payment_verified = False
    
    if order_id:
        try:
            order = Order.objects.get(kode_invoice=order_id)
            print(f"Order found: {order.id}, current status: {order.status_pembayaran}")
            
            # PENTING: Verifikasi status transaksi ke Midtrans API
            try:
                # Gunakan Core API untuk cek status transaksi
                core_api = midtransclient.CoreApi(
                    is_production=False,
                    server_key=settings.MIDTRANS_SERVER_KEY,
                    client_key=settings.MIDTRANS_CLIENT_KEY
                )
                status_response = core_api.transactions.status(order.kode_invoice)
                print("=== MIDTRANS TRANSACTION STATUS ===")
                print(json.dumps(status_response, indent=2))
                
                transaction_status = status_response.get('transaction_status')
                fraud_status = status_response.get('fraud_status', 'accept')
                
                # Hanya set 'paid' jika Midtrans confirm sukses
                if transaction_status == 'capture':
                    if fraud_status == 'accept':
                        order.status_pembayaran = 'paid'
                        payment_verified = True
                        print("Payment verified: capture + accept")
                elif transaction_status == 'settlement':
                    order.status_pembayaran = 'paid'
                    payment_verified = True
                    print("Payment verified: settlement")
                elif transaction_status == 'pending':
                    order.status_pembayaran = 'pending'
                    print("Payment pending")
                elif transaction_status in ['deny', 'cancel', 'expire']:
                    order.status_pembayaran = 'cancelled' if transaction_status in ['deny', 'cancel'] else 'expire'
                    print(f"Payment failed: {transaction_status}")
                
                # Simpan payment details dari Midtrans
                order.midtrans_transaction_id = status_response.get('transaction_id')
                order.payment_type = status_response.get('payment_type')
                
                # Handle VA number jika ada
                va_numbers = status_response.get('va_numbers', [])
                if va_numbers:
                    order.bank = va_numbers[0].get('bank')
                    order.va_number = va_numbers[0].get('va_number')
                
                order.save()
                print(f"Order status updated to: {order.status_pembayaran}")
                
            except Exception as e:
                print(f"Error verifying Midtrans status: {e}")
                # Jika gagal verifikasi, JANGAN ubah status ke paid
                # Biarkan notification handler dari Midtrans yang update
                
        except Order.DoesNotExist:
            print(f"Order not found for kode_invoice: {order_id}")
    else:
        print("No order_id in GET")
    
    context = {
        'order': order,
        'payment_verified': payment_verified,
    }
    return render(request, 'home/payment_success.html', context)


@login_required
def payment(request, order_id):
    """View untuk menampilkan halaman pembayaran untuk order tertentu"""
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status_pembayaran != 'pending':
        messages.error(request, "Pembayaran untuk pesanan ini tidak dapat diproses.")
        return redirect('home:user_orders')

    # Jika belum ada snap_token, buat transaksi baru
    if not order.snap_token:
        try:
            profile = order.profile
            order_items = OrderItem.objects.filter(order=order)
            if not order_items.exists():
                messages.error(request, "Order item kosong.")
                return redirect('home:user_orders')

            total_harga = sum(item.harga_satuan * item.qty for item in order_items)
            total_berat = sum(item.produk.berat * item.qty for item in order_items)

            try:
                ongkir = hitung_ongkir(profile.city_id, total_berat)
            except Exception as e:
                messages.error(request, f"Gagal mendapatkan ongkos kirim: {str(e)}")
                return redirect('home:user_orders')
            if not ongkir:
                messages.error(request, "Gagal mendapatkan ongkos kirim.")
                return redirect('home:user_orders')

            total_bayar = total_harga + ongkir

            # Update order totals
            order.total_harga = total_harga
            order.total_ongkir = ongkir
            order.total_bayar = total_bayar
            order.save()

            # Kirim ke Midtrans
            snap = midtransclient.Snap(
                is_production=False,
                server_key=settings.MIDTRANS_SERVER_KEY,
                client_key=settings.MIDTRANS_CLIENT_KEY
            )

            transaction = {
                "transaction_details": {
                    "order_id": order.kode_invoice,
                    "gross_amount": int(total_bayar),
                },
                "item_details": [
                    {
                        "id": str(item.produk.id),
                        "price": int(float(item.harga_satuan)),
                        "quantity": item.qty,
                        "name": item.produk.nama
                    }
                    for item in order_items
                ] + [
                    {
                        "id": "ongkir",
                        "price": int(ongkir),
                        "quantity": 1,
                        "name": "Shipping Cost"
                    }
                ],
                "customer_details": {
                    "first_name": order.user.full_name,
                    "last_name": "",
                    "email": order.user.email,
                    "phone": order.user.phone,
                    "address": profile.address,
                },
                "shipping_address": {
                    "first_name": order.user.full_name,
                    "last_name": "",
                    "phone": order.user.phone,
                    "address": profile.address,
                    "city": profile.city,
                    "postal_code": profile.zip_code
                }
            }
            snap_response = snap.create_transaction(transaction)
            if 'token' in snap_response:
                order.snap_token = snap_response['token']
                order.save()
            else:
                messages.error(request, "Gagal membuat token pembayaran.")
                return redirect('home:user_orders')
        except Exception as e:
            messages.error(request, f"Gagal membuat transaksi: {str(e)}")
            return redirect('home:user_orders')

    context = {
        'order': order,
        'midtrans_client_key': settings.MIDTRANS_CLIENT_KEY,
    }
    return render(request, 'home/payment.html', context)

def get_ongkir(request):
    """API view to calculate shipping cost for given city_id and weight"""
    city_id = request.GET.get('city_id')
    weight = request.GET.get('weight')
    if not city_id or not weight:
        return JsonResponse({'error': 'city_id and weight required'}, status=400)
    try:
        ongkir = hitung_ongkir(city_id, int(weight))
        if not ongkir:
            return JsonResponse({'error': 'Tidak dapat menghitung ongkos kirim untuk kota yang dipilih'}, status=500)
        return JsonResponse({'ongkir': ongkir})
    except ValueError:
        return JsonResponse({'error': 'Berat harus berupa angka'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def get_provinces_view(request):
    """API view to return list of provinces from Raja Ongkir"""
    provinces = get_provinces()
    return JsonResponse({'provinces': provinces})

@login_required
def get_cities_view(request):
    """API view to return list of cities for a given province_id from Raja Ongkir"""
    province_id = request.GET.get('province_id')
    if not province_id:
        return JsonResponse({'error': 'province_id required'}, status=400)
    cities = get_cities(province_id)
    return JsonResponse({'cities': cities})

@login_required
def update_profile_city(request):
    """AJAX view to update user's profile city_id when selecting city on checkout"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            city_id = data.get('city_id')
            province_name = data.get('province_name')
            city_name = data.get('city_name')

            if not city_id:
                return JsonResponse({'error': 'city_id required'}, status=400)

            profile = Profile.objects.get(user=request.user)
            profile.city_id = city_id
            profile.province = province_name
            profile.city = city_name
            profile.save()

            return JsonResponse({'success': True})
        except Profile.DoesNotExist:
            return JsonResponse({'error': 'Profile not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)
