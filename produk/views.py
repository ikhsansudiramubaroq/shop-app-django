from django.shortcuts import render, get_object_or_404, redirect  # Import fungsi untuk menangani request dan manipulasi data
from django.contrib.auth.decorators import login_required, user_passes_test  # Import decorator untuk membatasi akses berdasarkan autentikasi
from .models import Produk, Kategori, Ulasan  # Import model yang digunakan dalam aplikasi
from .forms import ProdukForm, KategoriForm, UlasanForm  # Import form untuk menangani input data dari pengguna
from order.models import Order, OrderItem  # Import model Order dan OrderItem untuk cek pembelian

# ✅ Fungsi untuk mengecek apakah user adalah admin atau pemilik toko
def is_admin_or_owner(user):
    """
    Mengecek apakah user memiliki izin sebagai admin atau pemilik toko.
    - Hanya user yang login dan memiliki role 'admin_toko', 'staff', atau 'superuser' yang diizinkan.
    """
    return user.is_authenticated and (user.is_staff or user.is_superuser or user.role == 'admin_toko')

# ✅ Menampilkan daftar produk
@login_required  # User harus login terlebih dahulu sebelum mengakses halaman ini
@user_passes_test(is_admin_or_owner)  # Hanya user dengan izin admin atau pemilik toko yang bisa mengakses
def daftar_produk(request):
    """
    Menampilkan daftar semua produk dengan opsi filter berdasarkan kategori.
    - Produk ditampilkan dalam urutan terbaru (dari ID terbesar ke terkecil).
    - Jika ada parameter kategori dalam request, hanya produk dalam kategori tersebut yang ditampilkan.
    """
    kategori = request.GET.get('kategori')  # Ambil parameter kategori dari URL (jika ada)
    produk_list = Produk.objects.all().order_by('-id')  # Ambil semua produk, urutkan dari terbaru
    kategori_list = Kategori.objects.all()  # Ambil semua kategori untuk filter

    if kategori:  # Jika ada kategori yang dipilih oleh user di URL
        produk_list = produk_list.filter(kategori__nama__iexact=kategori)  # Filter produk berdasarkan kategori (tidak case-sensitive)

    return render(request, 'produk/daftar_produk.html', {'produk_list': produk_list, 'kategori_list': kategori_list})

# ✅ Menambahkan produk baru
@login_required
@user_passes_test(is_admin_or_owner)
def tambah_produk(request):
    """
    Menambahkan produk baru ke dalam database.
    - Hanya bisa dilakukan oleh admin atau pemilik toko.
    - Jika request method adalah POST, form akan diproses dan data akan disimpan.
    - Jika bukan POST, akan ditampilkan form kosong untuk diisi.
    """
    if request.method == 'POST':  # Jika form dikirim dengan metode POST
        form = ProdukForm(request.POST, request.FILES)  # Ambil data dari form, termasuk file (misalnya gambar produk)
        if form.is_valid():  # Periksa apakah form valid
            produk = form.save(commit=False)  # Simpan form tetapi belum commit ke database
            produk.status = True  # Pastikan produk dalam keadaan aktif
            produk.save()  # Simpan produk ke database
            return redirect('daftar_produk')  # Redirect ke daftar produk setelah sukses menambahkan
    else:
        form = ProdukForm()  # Jika bukan POST, tampilkan form kosong
    return render(request, 'produk/form_produk.html', {'form': form})

# ✅ Mengedit produk
@login_required
@user_passes_test(is_admin_or_owner)
def edit_produk(request, produk_id):
    """
    Mengedit produk berdasarkan ID.
    - Produk akan dicari berdasarkan ID, jika tidak ditemukan akan menampilkan halaman 404.
    - Jika request adalah POST, data akan divalidasi dan diperbarui di database.
    - Jika bukan POST, form akan diisi dengan data produk yang sudah ada.
    """
    produk = get_object_or_404(Produk, id=produk_id)  # Ambil produk berdasarkan ID atau tampilkan error 404 jika tidak ditemukan
    if request.method == 'POST':
        form = ProdukForm(request.POST, request.FILES, instance=produk)  # Gunakan instance produk untuk memperbarui data lama
        if form.is_valid():
            produk = form.save(commit=False)
            produk.status = True  # Pastikan produk tetap aktif setelah diedit
            produk.save()
            return redirect('daftar_produk')
    else:
        form = ProdukForm(instance=produk)  # Isi form dengan data produk yang ada
    return render(request, 'produk/form_produk.html', {'form': form, 'produk': produk})

# ✅ Menampilkan detail produk
def detail_produk(request, produk_id):
    """
    Menampilkan detail produk berdasarkan ID.
    """
    produk = get_object_or_404(Produk, id=produk_id)
    return render(request, 'produk/detail_produk.html', {'produk': produk})

# ✅ Menonaktifkan produk
@login_required
@user_passes_test(is_admin_or_owner)
def nonaktifkan_produk(request, produk_id):
    """
    Menonaktifkan produk agar tidak bisa ditampilkan di katalog.
    """
    produk = get_object_or_404(Produk, id=produk_id)
    produk.status = False  # Ubah status produk menjadi tidak aktif
    produk.save()
    return redirect('daftar_produk')

# ✅ Mengaktifkan kembali produk
@login_required
@user_passes_test(is_admin_or_owner)
def aktifkan_produk(request, produk_id):
    """
    Mengaktifkan kembali produk yang sebelumnya dinonaktifkan.
    """
    produk = get_object_or_404(Produk, id=produk_id)
    produk.status = True  # Ubah status produk menjadi aktif
    produk.save()
    return redirect('daftar_produk')

# ✅ Menampilkan daftar kategori
@login_required
@user_passes_test(is_admin_or_owner)
def daftar_kategori(request):
    """
    Menampilkan daftar kategori produk.
    """
    kategori = Kategori.objects.all()
    return render(request, "produk/daftar_kategori.html", {"kategori": kategori})

# ✅ Menambahkan kategori baru
@login_required
@user_passes_test(is_admin_or_owner)
def tambah_kategori(request):
    """
    Menambahkan kategori baru ke dalam database.
    """
    if request.method == "POST":
        form = KategoriForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("daftar_kategori")
    else:
        form = KategoriForm()
    return render(request, "produk/form_kategori.html", {"form": form})

# ✅ Mengedit kategori
@login_required
@user_passes_test(is_admin_or_owner)
def edit_kategori(request, id):
    """
    Mengedit kategori berdasarkan ID.
    """
    kategori = get_object_or_404(Kategori, id=id)
    if request.method == "POST":
        form = KategoriForm(request.POST, instance=kategori)
        if form.is_valid():
            form.save()
            return redirect("daftar_kategori")
    else:
        form = KategoriForm(instance=kategori)
    return render(request, "produk/form_kategori.html", {"form": form})

# ✅ Menghapus kategori
@login_required
@user_passes_test(is_admin_or_owner)
def hapus_kategori(request, id):
    """
    Menghapus kategori berdasarkan ID.
    """
    kategori = get_object_or_404(Kategori, id=id)
    kategori.delete()
    return redirect("daftar_kategori")

# ✅ Menampilkan daftar ulasan produk
@login_required
@user_passes_test(is_admin_or_owner)
def daftar_ulasan(request):
    """
    Menampilkan daftar ulasan produk.
    """
    ulasan_list = Ulasan.objects.all()
    return render(request, 'ulasan/daftar_ulasan.html', {'ulasan_list': ulasan_list})

# ✅ Mengedit ulasan
@login_required
@user_passes_test(is_admin_or_owner)
def edit_ulasan(request, ulasan_id):
    """
    Mengedit ulasan berdasarkan ID.
    """
    ulasan = get_object_or_404(Ulasan, id=ulasan_id)
    if request.method == 'POST':
        form = UlasanForm(request.POST, instance=ulasan)
        if form.is_valid():
            form.save()
            return redirect('daftar_ulasan')
    else:
        form = UlasanForm(instance=ulasan)
    return render(request, 'ulasan/form_ulasan.html', {'form': form})

# ✅ Menambahkan ulasan produk oleh pelanggan
@login_required
def tambah_ulasan(request, produk_id):
    """
    Menambahkan ulasan untuk produk jika user telah membelinya.
    """
    produk = get_object_or_404(Produk, id=produk_id)
    # Cek apakah user pernah membeli produk ini melalui OrderItem yang sudah dibayar
    pernah_beli = OrderItem.objects.filter(
        order__user=request.user,
        produk=produk,
        order__status_pembayaran='paid'
    ).exists()
    if not pernah_beli:
        return redirect('detail_produk', produk_id=produk_id)

    if request.method == 'POST':
        form = UlasanForm(request.POST)
        if form.is_valid():
            ulasan = form.save(commit=False)
            ulasan.produk = produk
            ulasan.user = request.user
            ulasan.save()
            return redirect('detail_produk', produk_id=produk_id)
    else:
        form = UlasanForm()

    return render(request, 'ulasan/form_ulasan.html', {'form': form, 'produk': produk})
