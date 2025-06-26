from django.shortcuts import render

# Create your views here.
def dashboard_ventas(request):
    return render(request, "Ventas/ventas.html")

def formulario_ventas(request):
    return render(request, "Ventas/formulario_ventas.html")