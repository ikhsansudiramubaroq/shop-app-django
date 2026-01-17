from django.contrib import admin
from django.urls import path, include  # Import path untuk routing
from . import views  # Import views dari app home
from django.conf import settings  # Import settings dari Django
from django.conf.urls.static import static

app_name = 'home'  # Menetapkan namespace untuk app home

urlpatterns = [
    path('', views.daftar_produk, name='index'),  # Mengarahkan halaman utama ke index home user
    path('user_info/', views.user_info, name='user_info'),  # Mengarahkan halaman user-info ke fungsi user_info
    path('orders/', views.user_orders, name='user_orders'),  # Mengarahkan halaman pesanan user ke fungsi user_orders
    path('order-detail/<int:order_id>/', views.order_detail, name='order_detail'),  # API untuk detail pesanan
    path('get-provinces/', views.get_provinces, name='get_provinces'),
    path('get-cities/<int:province_id>/', views.get_cities, name='get_cities'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)  # Menambahkan URL untuk media file
