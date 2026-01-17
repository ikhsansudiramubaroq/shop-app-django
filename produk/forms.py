from django import forms
from .models import Produk, Kategori, Ulasan

class ProdukForm(forms.ModelForm):
    class Meta:
        model = Produk
        fields = ['nama', 'kategori', 'harga', 'stok', 'deskripsi', 'gambar']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control','Placeholder': 'Masukkan Nama Produk'}),
            'kategori': forms.Select(attrs={'class': 'form-control'}),
            'harga': forms.NumberInput(attrs={'class': 'form-control','Placeholder': 'Masukkan Harga Produk'}),
            'stok': forms.NumberInput(attrs={'class': 'form-control','Placeholder': 'Masukkan Stok Produk'}),
            'deskripsi': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'gambar': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
        }

    def __init__(self, *args, **kwargs):
        # menambahkan opsi kosong di awal dropdown kategori
        super(ProdukForm, self).__init__(*args, **kwargs) 
        # membuat placeholder yang tidak bisa dipilih
        self.fields['kategori'].choices = [('', 'Pilih Kategori')] + list(self.fields['kategori'].choices)



class KategoriForm(forms.ModelForm):
    class Meta:
        model = Kategori
        fields = ["nama"]

class UlasanForm(forms.ModelForm):
    class Meta:
        model = Ulasan
        fields = ['rating', 'komentar']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'komentar': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }