# Proyek Toko Online
Menggunakan Framework django, Rajaongkir API, Midtrans API, Celery API, Twilio API

### 
 # 1. Instalasi
   - Membuat Proyek Django
   - install venv 
   - install libray yang dibutuhkan dalam APP termasuk Semua API
 # 2. Konfigurasi
   - konfigurasi templates, static, media
   - konfigurasi database
   - konfigurasi API
 # 3. Langkah membuat APP
   - Crud Produk termasuk view,model, dll
   - Membuat AUTH bawaan django dan Abstracuser sebagai custom user untuk login apps
   - Membuat fungsi cart dan menggunakan context_processors
   - Membuat fungsi checkout dan pembayaran pada apps order termasuk rajaongkir,midtrans 

 # 4. Planning
   - pembayaran ditampilan di halaman backend dan user yang memesan
   - Membuat fungsi untuk mengirimkan pesan kepada pelanggan menggunakan twilio atau midtrans callback dijalankan
   - api celery untuk laporan 
   - web dirapihkan 
   - Membuat fungsi untuk mengirimkan email kepada pelanggan menggunakan django email backend
   - halaman pesanan saya dan bisa print invoice
   - masih banyak lainnya