from django import forms
from Usuarios.models import Cliente
import re

def validar_rut_chileno(value):
    """Valida formato y dígito verificador de RUT chileno"""
    # Limpiar RUT
    rut = re.sub(r'[.\s-]', '', value.upper())
    
    if not re.match(r"^\d{1,8}[0-9K]$", rut):
        raise forms.ValidationError("Formato de RUT inválido. Use formato: 12345678-9")
    
    cuerpo = rut[:-1]
    dv = rut[-1]
    
    # Calcular dígito verificador
    suma = 0
    multiplo = 2
    for c in reversed(cuerpo):
        suma += int(c) * multiplo
        multiplo = multiplo < 7 and multiplo + 1 or 2
    
    dv_esperado = 11 - (suma % 11)
    dv_esperado = "0" if dv_esperado == 11 else "K" if dv_esperado == 10 else str(dv_esperado)
    
    if dv != dv_esperado:
        raise forms.ValidationError("Dígito verificador incorrecto.")

def formatear_rut(value):
    """Formatea RUT al estándar 11111111-1"""
    if not value:
        return value
    
    # Limpiar RUT
    cleaned = re.sub(r'[.\s-]', '', value.upper())
    
    # Añadir guión si no existe
    if len(cleaned) >= 2 and '-' not in cleaned:
        cleaned = cleaned[:-1] + '-' + cleaned[-1]
    
    return cleaned

class ClienteForm(forms.ModelForm):
    dni = forms.CharField(
        label='RUT',
        max_length=12,
        validators=[validar_rut_chileno],
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-400',
            'placeholder': '12345678-9',
            'pattern': r'[0-9]{1,8}-[0-9kK]{1}'
        })
    )
    
    class Meta:
        model = Cliente
        fields = ['nombre', 'apellido', 'dni', 'telefono', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-400',
                'placeholder': 'Nombre del cliente'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-400',
                'placeholder': 'Apellido del cliente'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-400',
                'placeholder': '+56 9 1234 5678'
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-400',
                'placeholder': 'Dirección del cliente'
            }),
        }
        labels = {
            'nombre': 'Nombre *',
            'apellido': 'Apellido *',
            'dni': 'RUT *',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
        }

    def clean_dni(self):
        """Limpia y formatea el RUT"""
        dni = self.cleaned_data.get('dni')
        if dni:
            return formatear_rut(dni)
        return dni

    def clean(self):
        cleaned_data = super().clean()
        nombre = cleaned_data.get('nombre')
        apellido = cleaned_data.get('apellido')
        
        if nombre:
            cleaned_data['nombre'] = nombre.strip().title()
        if apellido:
            cleaned_data['apellido'] = apellido.strip().title()
            
        return cleaned_data