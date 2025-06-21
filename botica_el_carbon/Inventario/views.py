from django.shortcuts import render

# Create your views here.

def dashboard_inventario(request):
    return render(request, "Inventario/dashboard_inventario.html")
