from django import forms  # Import modul forms dari Django
from akun.models import Profile  # Import model Profile yang akan digunakan dalam form

class ProfileForm(forms.ModelForm):
    """Form untuk mengupdate profil user"""

    class Meta:
        model = Profile  # Menggunakan model Profile sebagai referensi
        fields = ['photo', 'address', 'city', 'province', 'zip_code','city_id']  # Field yang bisa diubah oleh user

        # Tambahkan widget untuk mengatur tampilan form di HTML
        widgets = {
    'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
    'zip_code': forms.TextInput(attrs={'class': 'form-control'}),
    'province': forms.HiddenInput(),  # disembunyikan, kita pakai select manual di template
    'city': forms.HiddenInput(),      # disembunyikan, pakai select manual
    'city_id': forms.HiddenInput(),  # bisa juga readonly di template kalau mau kelihatan
}

