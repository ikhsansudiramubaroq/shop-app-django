from django.shortcuts import render , redirect
# Create your views here.
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    role = request.session.get("role")  # Ambil role dari session
    if role != "admin_toko":
        return redirect("home:index")  # Jika bukan admin_toko, redirect ke home

    return render(request, 'dashboard/dashboard.html')
