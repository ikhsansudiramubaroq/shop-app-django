from django.db import models
from django.conf import settings  # Tambahkan ini untuk menggunakan AUTH_USER_MODEL


# Model Kategori Produk
class Kategori(models.Model):
    nama = models.CharField(max_length=100)

    def __str__(self):
        return self.nama

# Model Produk
class Produk(models.Model):
    nama = models.CharField(max_length=200)
    kategori = models.ForeignKey(Kategori, on_delete=models.CASCADE)
    harga = models.DecimalField(max_digits=10, decimal_places=2)
    stok = models.PositiveIntegerField()
    deskripsi = models.TextField(blank=True, null=True)
    berat = models.PositiveIntegerField(default=0)  # Berat dalam gram
    gambar = models.ImageField(upload_to='media/gambar/', default='media/gambar/default.png')
    status = models.BooleanField(default=True)  # True = Aktif, False = Tidak Aktif

    def __str__(self):
        return self.nama

# Model Ulasan Produk
class Ulasan(models.Model):
    produk = models.ForeignKey("Produk", on_delete=models.CASCADE, related_name="ulasan")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # Gunakan custom user
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # Skala 1 sampai 5
    komentar = models.TextField(blank=True, null=True)
    tanggal = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.produk.nama}"  # Gunakan email karena `username` tidak ada

    class Meta:
        unique_together = ("produk", "user")  # Mencegah user memberikan ulasan lebih dari satu kali