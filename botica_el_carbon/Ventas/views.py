from django.shortcuts import render
from django.http import JsonResponse
from .forms import VentaForm, ClienteForm

# Create your views here.
def dashboard_ventas(request):
    return render(request, "Ventas/ventas.html")

def formulario_ventas(request):
    form = VentaForm()
    cliente_form = ClienteForm()
    return render(request, "Ventas/formulario_ventas.html", {
        "form": form,
        "cliente_form": cliente_form
    })

def registrar_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            return JsonResponse({
                'success': True,
                'cliente': {
                    'id': cliente.id,
                    'nombre': cliente.nombre,
                    'apellido': cliente.apellido,
                    'dni': cliente.dni,
                }
            })
        else:
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    return JsonResponse({'success': False}, status=400)