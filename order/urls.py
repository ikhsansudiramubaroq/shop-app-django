from django.urls import path
from . import views

app_name = 'order'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('create-transaction/', views.create_transaction, name='create_transaction'),
    path('payment/notification/', views.midtrans_notification, name='midtrans_notification'),
    path('payment/success/', views.payment_success, name='payment_success'),  # buat view ini nanti
    path('payment/<int:order_id>/', views.payment, name='payment'),  # halaman pembayaran untuk order tertentu
    path('get-ongkir/', views.get_ongkir, name='get_ongkir'),
    path('api/provinces/', views.get_provinces_view, name='get_provinces'),
    path('api/cities/', views.get_cities_view, name='get_cities'),
    path('api/update-profile-city/', views.update_profile_city, name='update_profile_city'),
]
