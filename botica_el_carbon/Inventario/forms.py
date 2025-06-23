from django import forms
from .models import Producto, EntradaStock, Laboratorio, Proveedor

class LaboratorioForm(forms.ModelForm):
    class Meta:
        model = Laboratorio
        fields = '__all__'
        exclude = ['fecha_registro']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del laboratorio (requerido)'
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección (opcional)'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono (opcional)'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email (opcional)'
            }),
            'contacto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Persona de contacto (opcional)'
            }),
        }
        labels = {
            'nombre': 'Nombre del Laboratorio *',
            'direccion': 'Dirección',
            'telefono': 'Teléfono',
            'email': 'Email',
            'contacto': 'Contacto',
        }
        help_texts = {
            'nombre': 'Este campo es obligatorio',
            'direccion': 'Campo opcional',
            'telefono': 'Campo opcional',
            'email': 'Campo opcional',
            'contacto': 'Campo opcional',
        }

class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = '__all__'
        exclude = ['fecha_registro']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del proveedor (requerido)'
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'RUT (opcional)'
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección (opcional)'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono (opcional)'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email (opcional)'
            }),
            'contacto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Persona de contacto (opcional)'
            }),
        }
        labels = {
            'nombre': 'Nombre del Proveedor *',
            'rut': 'RUT',
            'direccion': 'Dirección',
            'telefono': 'Teléfono',
            'email': 'Email',
            'contacto': 'Contacto',
        }
        help_texts = {
            'nombre': 'Este campo es obligatorio',
            'rut': 'Campo opcional',
            'direccion': 'Campo opcional',
            'telefono': 'Campo opcional',
            'email': 'Campo opcional',
            'contacto': 'Campo opcional',
        }

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = '__all__'
        widgets = {
            'Nombre': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Nombre del producto'
            }),
            'Genérico': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Nombre genérico'
            }),
            'Laboratorio': forms.TextInput(attrs={
                'class': 'form-control autocomplete-laboratorio', 
                'placeholder': 'Buscar laboratorio...',
                'autocomplete': 'off',
                'data-url': 'buscar-laboratorio-ajax'
            }),
            'Proveedor': forms.TextInput(attrs={
                'class': 'form-control autocomplete-proveedor', 
                'placeholder': 'Buscar proveedor...',
                'autocomplete': 'off',
                'data-url': 'buscar-proveedor-ajax'
            }),
            'Principio_Activo': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Principio activo'
            }),
            'Codigo_de_Barras': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Código de barras'
            }),
            'Precio': forms.NumberInput(attrs={
                'class': 'form-control', 
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'Stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
            'Stock_Critico': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
            'Fecha_de_Ingreso': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'Fecha_de_Vencimiento': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'Lote': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Número de lote'
            }),
            'Numero_de_factura': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Número de factura'
            }),
            'Fecha_de_factura': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'Orden_de_compra': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Orden de compra'
            }),
        }
        labels = {
            'Nombre': 'Nombre del Producto',
            'Genérico': 'Nombre Genérico',
            'Laboratorio': 'Laboratorio',
            'Proveedor': 'Proveedor',
            'Principio_Activo': 'Principio Activo',
            'Codigo_de_Barras': 'Código de Barras',
            'Precio': 'Precio ($)',
            'Stock': 'Stock Actual',
            'Stock_Critico': 'Stock Crítico',
            'Fecha_de_Ingreso': 'Fecha de Ingreso',
            'Fecha_de_Vencimiento': 'Fecha de Vencimiento',
            'Lote': 'Lote',
            'Numero_de_factura': 'Número de Factura',
            'Fecha_de_factura': 'Fecha de Factura',
            'Orden_de_compra': 'Orden de Compra',
        }

class EntradaStockForm(forms.ModelForm):
    class Meta:
        model = EntradaStock
        fields = ['producto', 'cantidad', 'motivo', 'proveedor', 'numero_de_factura', 
                 'orden_de_compra', 'lote', 'fecha_de_vencimiento', 'fecha_de_ingreso', 
                 'precio_unitario']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control', 
                'min': '1',
                'placeholder': 'Cantidad a ingresar'
            }),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Motivo de la entrada'
            }),
            'proveedor': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Proveedor'
            }),
            'numero_de_factura': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de factura'
            }),
            'orden_de_compra': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Orden de compra'
            }),
            'lote': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Lote'
            }),
            'fecha_de_vencimiento': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'fecha_de_ingreso': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'precio_unitario': forms.NumberInput(attrs={
                'class': 'form-control', 
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
        }
        labels = {
            'producto': 'Producto',
            'cantidad': 'Cantidad',
            'motivo': 'Motivo',
            'proveedor': 'Proveedor',
            'numero_de_factura': 'Número de Factura',
            'orden_de_compra': 'Orden de Compra',
            'lote': 'Lote',
            'fecha_de_vencimiento': 'Fecha de Vencimiento',
            'fecha_de_ingreso': 'Fecha de Ingreso',
            'precio_unitario': 'Precio Unitario',
        }