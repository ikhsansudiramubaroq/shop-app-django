from django.urls import path
from . import views

# mengarahkan aplikasi awal/dashbord ke views.index
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
]