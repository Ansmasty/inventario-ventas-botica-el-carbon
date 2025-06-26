from django import forms
from Usuarios.models import Cliente
import re

FORMA_PAGO_CHOICES = [
    ('efectivo', 'Efectivo'),
    ('tarjeta', 'Tarjeta'),
]

class VentaForm(forms.Form):
    cliente = forms.CharField(label="Cliente", required=False, widget=forms.TextInput(attrs={
        'class': 'w-full px-4 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-400',
        'placeholder': 'Nombre del cliente (opcional)'
    }))
    forma_pago = forms.ChoiceField(label="Forma de pago", choices=FORMA_PAGO_CHOICES, widget=forms.RadioSelect)
    monto_entregado = forms.DecimalField(label="Monto entregado", required=False, min_value=0, decimal_places=2)


def validar_rut_chileno(value):
    rut = value.replace(".", "").replace("-", "").upper()
    if not re.match(r"^\d{1,8}[0-9K]$", rut):
        raise forms.ValidationError("Formato de RUT inválido.")
    cuerpo = rut[:-1]
    dv = rut[-1]
    suma = 0
    multiplo = 2
    for c in reversed(cuerpo):
        suma += int(c) * multiplo
        multiplo = multiplo < 7 and multiplo + 1 or 2
    dv_esperado = 11 - (suma % 11)
    dv_esperado = "0" if dv_esperado == 11 else "K" if dv_esperado == 10 else str(dv_esperado)
    if dv != dv_esperado:
        raise forms.ValidationError("Dígito verificador incorrecto.")

class ClienteForm(forms.ModelForm):
    dni = forms.CharField(validators=[validar_rut_chileno])
    class Meta:
        model = Cliente
        fields = ['nombre', 'apellido', 'dni', 'telefono', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded', 'placeholder': 'Nombre'}),
            'apellido': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded', 'placeholder': 'Apellido'}),
            'dni': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded', 'placeholder': 'RUT o DNI'}),
            'telefono': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded', 'placeholder': 'Teléfono'}),
            'direccion': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded', 'placeholder': 'Dirección'}),
        }

