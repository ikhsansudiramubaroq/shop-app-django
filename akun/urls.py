from django.urls import path  # Import path untuk mendefinisikan URL
from .views import register_view, login_view, logout_view  # Import views yang akan digunakan

app_name = "akun"  # Menetapkan namespace agar mudah digunakan dalam pemanggilan URL

urlpatterns = [
    path("register/", register_view, name="register"),  # URL untuk registrasi user
    path("login/", login_view, name="login"),  # URL untuk login user
    path("logout/", logout_view, name="logout"),  # URL untuk logout user


]
