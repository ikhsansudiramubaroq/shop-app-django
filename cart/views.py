from django.shortcuts import render, redirect, get_object_or_404
# `render` digunakan untuk merender halaman HTML dengan data, `redirect` digunakan untuk mengarahkan ke halaman lain setelah melakukan aksi, 
# dan `get_object_or_404` digunakan untuk mengambil objek dari database atau mengembalikan error 404 jika tidak ditemukan.
from django.contrib.auth.decorators import login_required
# `login_required` adalah decorator yang memastikan bahwa pengguna harus login untuk mengakses view ini. 
# Jika pengguna belum login, akan diarahkan ke halaman login.
from django.contrib import messages
# `messages` digunakan untuk memberikan pesan kepada pengguna (misalnya sukses atau error), yang dapat ditampilkan di tampilan.
from produk.models import Produk
# Impor model `Produk` yang digunakan untuk mengambil data produk yang ada di database.
from .models import Cart, CartItem
# Mengimpor model `Cart` dan `CartItem` dari aplikasi ini (cart), yang digunakan untuk menyimpan data keranjang belanja dan item-item di dalamnya.
from datetime import datetime
# `datetime` digunakan untuk memanipulasi dan membuat tanggal dan waktu. Di sini digunakan untuk membuat kode invoice.
from django.utils.dateparse import parse_datetime
# `parse_datetime` digunakan untuk mengubah string tanggal menjadi objek datetime.
from django.utils.timezone import make_aware, is_aware
# `make_aware` digunakan untuk memastikan bahwa waktu yang dibuat sesuai dengan zona waktu yang benar, 
# sedangkan `is_aware` digunakan untuk mengecek apakah waktu tersebut sudah aware dengan zona waktu.
import json
# `json` digunakan untuk mengonversi data Python ke format JSON, atau sebaliknya.
from django.http import JsonResponse

@login_required
def add_to_cart(request, produk_id):
    """
    Fungsi untuk menambahkan produk ke dalam cart user.
    User harus login terlebih dahulu untuk bisa menambahkan produk ke cart.
    """
    produk = get_object_or_404(Produk, id=produk_id)  # Ambil produk berdasarkan ID
    # Fungsi ini memastikan bahwa produk yang diminta ada di database, jika tidak ditemukan akan mengembalikan error 404.
    # Produk akan dicari berdasarkan id yang diberikan. Jika produk dengan id tersebut tidak ada, maka akan muncul error 404.
    
    # Cek apakah user sudah memiliki cart, jika belum buat cart baru
    cart, created = Cart.objects.get_or_create(user=request.user)
    # Fungsi `get_or_create` digunakan untuk mencari cart berdasarkan user yang sedang login.
    # Jika cart tersebut tidak ada, maka cart baru akan dibuat secara otomatis.
    # Variabel `created` akan bernilai True jika cart baru dibuat, dan False jika cart sudah ada sebelumnya.
    # terdapat 2 variabel yaitu `cart` yang berisi objek Cart dan `created` yang menunjukkan apakah cart baru dibuat atau tidak.
    # terdapat 2 variabel karena menggunakan fungsi `get_or_create`, yang mengembalikan objek dan status apakah objek baru dibuat atau tidak.

    # Cek apakah produk sudah ada di cart user, jika ada tambahkan qty
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, produk=produk)
    # Fungsi `get_or_create` lagi-lagi digunakan untuk mencari apakah produk sudah ada dalam cart.
    # CartItem adalah item yang berisi produk tertentu dalam keranjang.
    # Jika produk sudah ada dalam cart, maka item_created akan bernilai False.
    # Jika produk belum ada di cart, maka item_created akan bernilai True dan produk tersebut akan ditambahkan.
    # Variabel `cart_item` berisi objek CartItem yang ditemukan atau dibuat baru. dan `item_created` menunjukkan apakah item baru dibuat atau tidak.
    # terdapat 2 variabel karena menggunakan fungsi `get_or_create`, yang mengembalikan objek dan status apakah objek baru dibuat atau tidak.

    if not item_created:
        cart_item.qty += 1  # Jika produk sudah ada, tambahkan jumlahnya bukan menambahkan entri baru
        cart_item.save()
        # Jika produk sudah ada di keranjang, kita hanya menambah jumlahnya (qty), bukan menambah item baru.
        # Fungsi save() digunakan untuk menyimpan perubahan yang sudah dilakukan pada item keranjang.
    
    # Pastikan created_at disimpan dalam format string ISO
    # format ISO adalah format standar untuk merepresentasikan tanggal dan waktu. dan digunakan untuk menyimpan waktu pembuatan cart.
    # biasanya format ISO adalah YYYY-MM-DDTHH:MM:SS±HH:MM, yang memudahkan untuk menyimpan dan membandingkan waktu.
    # dan digunakan untuk sistem yang berbeda timezone. dan untuk penggunaan API.
    # menghasilkans string output contohnya 2023-10-01T12:00:00+07:00
    created_at_iso = None
    if cart.created_at:
        created_at_iso = cart.created_at.isoformat() if is_aware(cart.created_at) else make_aware(cart.created_at).isoformat()
    # Mengecek apakah atribut `created_at` pada cart sudah aware terhadap timezone.
    # `is_aware(cart.created_at)` memeriksa apakah waktu sudah memiliki informasi timezone atau belum.
    # Jika sudah aware, waktu akan dikonversi menjadi format string ISO dengan `isoformat()`.
    # Jika waktu belum aware, maka `make_aware` akan menambahkan informasi timezone dan kemudian dikonversi ke format ISO.
    # Ini penting agar waktu pembuatan cart dapat disimpan dengan tepat di session atau di database.
    
    # Simpan data cart ke session dalam format JSON serializable
    cart_data = {
        "user": str(cart.user.id),  # ID user yang memiliki cart
        "created_at": created_at_iso,  # Waktu pembuatan cart dalam format ISO
        "items": {
            str(item.produk.id): {
                "nama": item.produk.nama,  # Nama produk
                "harga": str(item.produk.harga),  # Harga produk sebagai string
                "qty": item.qty  # Jumlah produk dalam cart
            }
            # fungsi for untuk membuat dictionary  dan pengulangan untuk setiap item dalam cart.
            for item in cart.items.all()  # Ambil semua item dari cart
        }
    }
    # Di sini, kita membuat dictionary `cart_data` yang akan disimpan di session. 
    # Cart data ini berisi informasi tentang user, waktu pembuatan cart, dan item-item yang ada di cart beserta detailnya.
    # Fungsi `cart.items.all()` mengambil semua item yang ada dalam cart untuk dimasukkan ke dalam dictionary.
    
    request.session['cart'] = json.dumps(cart_data)  # Simpan dalam format JSON string
    # `json.dumps(cart_data)` mengonversi data cart menjadi string JSON agar bisa disimpan dalam session.
    # Dengan cara ini, kita bisa menyimpan data dalam session meskipun dalam format dictionary.
    
    request.session.modified = True  # Pastikan session diperbarui
    # `request.session.modified = True` memastikan bahwa session diperbarui setelah perubahan data cart dilakukan.

    messages.success(request, f"{produk.nama} berhasil ditambahkan ke keranjang!")
    # Mengirimkan pesan sukses ke user yang menyatakan bahwa produk telah berhasil ditambahkan ke keranjang.
    # Pesan ini akan muncul sebagai notifikasi di UI menggunakan framework Django's `messages`.

    return redirect("cart:cart_detail")  # Arahkan ke halaman keranjang
    # Setelah produk berhasil ditambahkan ke keranjang, pengguna akan diarahkan ke halaman detail keranjang.
    # Fungsi `redirect()` digunakan untuk mengarahkan pengguna ke halaman yang dituju, dalam hal ini adalah `cart_detail`.

@login_required
def cart_detail(request):
    """
    Fungsi untuk menampilkan detail cart user.
    Hanya dapat diakses oleh user yang sudah login (karena menggunakan @login_required).
    """

    # Mencari atau membuat objek cart berdasarkan user yang sedang login.
    # Jika belum ada cart untuk user tersebut, maka otomatis akan dibuat cart baru.
    cart, created = Cart.objects.get_or_create(user=request.user)

    # Mengambil data cart dari session (jika ada).
    # Data ini biasanya berbentuk string JSON yang sebelumnya disimpan di session browser.
    # cart_data diambil dari fungsi `add_to_cart` yang menyimpan data cart ke session.
    cart_data = request.session.get("cart", None)

    # Cek apakah ada data cart dalam session
    if cart_data:
        try:
            # Mengubah data cart dari string JSON menjadi dictionary Python.
            cart_data = json.loads(cart_data)

            # Ambil data created_at dari dictionary tersebut.
            created_at = cart_data.get("created_at", None)

            # Jika created_at berupa string, konversi menjadi objek datetime Python
            if created_at and isinstance(created_at, str):
                cart_data["created_at"] = parse_datetime(created_at)

        except (json.JSONDecodeError, TypeError, ValueError):
            # Jika terjadi error parsing (data rusak atau format tidak valid),
            # maka cart_data dikosongkan agar tidak menyebabkan error pada template.
            cart_data = None

    # Render dan tampilkan halaman cart_detail.html
    # Dengan mengirimkan data cart (dari database) dan cart_data (dari session)
    return render(request, "home/cart_detail.html", {
        "cart": cart,
        "cart_data": cart_data
    })
    # Fungsi `render()` digunakan untuk merender template HTML dengan data yang diberikan.

@login_required
def remove_from_cart(request, produk_id):
    """
    Fungsi untuk menghapus produk dari cart user.
    """
    cart = get_object_or_404(Cart, user=request.user)
    # Mengambil cart milik user yang sedang login. Jika tidak ditemukan, akan memunculkan error 404.

    cart_item = get_object_or_404(CartItem, cart=cart, produk_id=produk_id)
    # Mengambil item cart berdasarkan produk_id. Jika item tidak ada, akan memunculkan error 404.

    cart_item.delete()  # Hapus produk dari cart
    # Menghapus produk tersebut dari keranjang.

    messages.success(request, "Produk berhasil dihapus dari keranjang.")
    # Mengirimkan pesan bahwa produk berhasil dihapus.

    return redirect("cart:cart_detail")
    # Setelah produk dihapus, pengguna diarahkan kembali ke halaman `cart_detail` untuk melihat update cart.


# fungsi update belum digunakan
@login_required  # Hanya user yang login yang boleh mengakses fungsi ini
def update_cart(request, produk_id, qty):
    """
    Fungsi untuk memperbarui jumlah item dalam keranjang belanja user.
    Jika qty > 0, maka item akan diperbarui.
    Jika qty <= 0, maka item akan dihapus dari keranjang.
    """

    # Ambil objek Cart milik user yang sedang login, atau tampilkan error 404 jika tidak ditemukan
    cart = get_object_or_404(Cart, user=request.user)

    # Ambil item cart berdasarkan produk_id dalam cart tersebut
    cart_item = get_object_or_404(CartItem, cart=cart, produk_id=produk_id)

    # Validasi qty
    try:
        qty = int(qty)
    except ValueError:
        return JsonResponse({'status': 'error', 'message': 'Jumlah produk tidak valid.'}, status=400)

    # Proses logika update atau hapus item berdasarkan nilai qty yang diberikan
    if qty > 0:
        # Jika jumlah lebih dari 0, maka update jumlah item
        cart_item.qty = qty
        cart_item.save()  # Simpan perubahan ke database
        message = f"Jumlah {cart_item.produk.nama} diperbarui menjadi {qty}."
    else:
        # Jika jumlah 0 atau kurang, hapus item dari cart
        cart_item.delete()
        message = f"{cart_item.produk.nama} dihapus dari keranjang."

    # Ambil data cart dari session (jika tersedia), default ke {} jika tidak ada
    cart_data = request.session.get("cart", {})

    if cart_data:
        # Ubah string JSON dari session menjadi dictionary Python
        cart_data = json.loads(cart_data)

        # Ambil dict item dari cart, jika tidak ada default ke dictionary kosong
        cart_items = cart_data.get("items", {})

        # Pastikan produk_id disimpan sebagai string karena JSON tidak support integer sebagai key
        produk_key = str(produk_id)

        if produk_key in cart_items:
            if qty > 0:
                # Update quantity produk di session jika qty > 0
                cart_items[produk_key]["qty"] = qty
            else:
                # Jika qty <= 0, hapus produk dari session
                del cart_items[produk_key]

        # Simpan kembali data cart ke session sebagai JSON string
        cart_data["items"] = cart_items
        request.session["cart"] = json.dumps(cart_data)

        # Tandai bahwa session telah diubah agar Django menyimpannya
        request.session.modified = True

    # Kirimkan response JSON agar AJAX bisa menangani hasilnya
    return JsonResponse({
        'status': 'success',
        'message': message,
        'new_qty': qty,  # Berikan qty baru untuk diperbarui di tampilan
    })
