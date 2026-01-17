from django.contrib import admin
from .models import Cart, CartItem  # Import model Cart dan CartItem

# Register your models here.
admin.site.register(Cart)
admin.site.register(CartItem)