# Import model Profile dari app akun
from akun.models import Profile

# Fungsi context processor: akan dipanggil otomatis oleh Django dan menerima objek request
def user_profile_context(request):
    """Menambahkan user_profile ke context global"""
    
    # Jika user sudah login (terautentikasi)
    if request.user.is_authenticated:
        # Ambil objek Profile yang sesuai dengan user yang sedang login
        # Gunakan .first() agar mengembalikan satu objek (bukan queryset)
        return {
            'user_profile': Profile.objects.filter(user=request.user).first()
        }
    
    # Jika belum login, kembalikan context kosong
    return {}
