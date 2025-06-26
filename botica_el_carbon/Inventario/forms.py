from django import forms
from .models import Producto, EntradaStock, Laboratorio, Proveedor, ProductoLaboratorio, ProductoProveedor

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
    # Campos adicionales para manejar las relaciones
    laboratorio_principal = forms.ModelChoiceField(
        queryset=Laboratorio.objects.all(),
        required=False,
        empty_label="Seleccionar laboratorio principal",
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Laboratorio Principal'
    )
    
    proveedor_principal = forms.ModelChoiceField(
        queryset=Proveedor.objects.all(),
        required=False,
        empty_label="Seleccionar proveedor principal",
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Proveedor Principal'
    )
    
    laboratorios_adicionales = forms.ModelMultipleChoiceField(
        queryset=Laboratorio.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Laboratorios Adicionales'
    )
    
    proveedores_adicionales = forms.ModelMultipleChoiceField(
        queryset=Proveedor.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Proveedores Adicionales'
    )

    class Meta:
        model = Producto
        fields = ['Nombre', 'Genérico', 'Laboratorio', 'Proveedor', 'Principio_Activo', 
                 'Codigo_de_Barras', 'Precio', 'Stock', 'Stock_Critico', 'Perecedero',
                 'Fecha_de_Ingreso', 'Fecha_de_Vencimiento', 'Lote', 'Numero_de_factura',
                 'Fecha_de_factura', 'Orden_de_compra']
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
                'step': '1',
                'min': '0',
                'placeholder': '0'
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
            'Perecedero': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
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
            'Nombre': 'Nombre del Producto *',
            'Genérico': 'Nombre Genérico',
            'Laboratorio': 'Laboratorio',
            'Proveedor': 'Proveedor',
            'Principio_Activo': 'Principio Activo',
            'Codigo_de_Barras': 'Código de Barras *',
            'Precio': 'Precio ($)',
            'Stock': 'Stock Inicial',
            'Stock_Critico': 'Stock Crítico',
            'Perecedero': 'Es Perecedero',
            'Fecha_de_Ingreso': 'Fecha de Ingreso',
            'Fecha_de_Vencimiento': 'Fecha de Vencimiento',
            'Lote': 'Lote',
            'Numero_de_factura': 'Número de Factura',
            'Fecha_de_factura': 'Fecha de Factura',
            'Orden_de_compra': 'Orden de Compra',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Si estamos editando un producto existente, precargar las relaciones
        if self.instance.pk:
            # Precargar laboratorio principal
            laboratorio_principal = self.instance.laboratorios.filter(
                productolaboratorio__es_principal=True
            ).first()
            if laboratorio_principal:
                self.fields['laboratorio_principal'].initial = laboratorio_principal

            # Precargar proveedor principal
            proveedor_principal = self.instance.proveedores.filter(
                productoproveedor__es_principal=True
            ).first()
            if proveedor_principal:
                self.fields['proveedor_principal'].initial = proveedor_principal

            # Precargar laboratorios adicionales
            laboratorios_adicionales = self.instance.laboratorios.filter(
                productolaboratorio__es_principal=False
            )
            self.fields['laboratorios_adicionales'].initial = laboratorios_adicionales

            # Precargar proveedores adicionales
            proveedores_adicionales = self.instance.proveedores.filter(
                productoproveedor__es_principal=False
            )
            self.fields['proveedores_adicionales'].initial = proveedores_adicionales

    def save(self, commit=True):
        producto = super().save(commit=commit)
        
        if commit:
            # Limpiar relaciones existentes
            ProductoLaboratorio.objects.filter(producto=producto).delete()
            ProductoProveedor.objects.filter(producto=producto).delete()
            
            # Manejar laboratorio principal
            laboratorio_principal = self.cleaned_data.get('laboratorio_principal')
            if laboratorio_principal:
                ProductoLaboratorio.objects.create(
                    producto=producto,
                    laboratorio=laboratorio_principal,
                    es_principal=True
                )
                # Actualizar campo legacy
                producto.Laboratorio = laboratorio_principal.nombre
            
            # Manejar proveedor principal
            proveedor_principal = self.cleaned_data.get('proveedor_principal')
            if proveedor_principal:
                ProductoProveedor.objects.create(
                    producto=producto,
                    proveedor=proveedor_principal,
                    es_principal=True
                )
                # Actualizar campo legacy
                producto.Proveedor = proveedor_principal.nombre
            
            # Manejar laboratorios adicionales
            laboratorios_adicionales = self.cleaned_data.get('laboratorios_adicionales', [])
            for laboratorio in laboratorios_adicionales:
                if laboratorio != laboratorio_principal:
                    ProductoLaboratorio.objects.create(
                        producto=producto,
                        laboratorio=laboratorio,
                        es_principal=False
                    )
            
            # Manejar proveedores adicionales
            proveedores_adicionales = self.cleaned_data.get('proveedores_adicionales', [])
            for proveedor in proveedores_adicionales:
                if proveedor != proveedor_principal:
                    ProductoProveedor.objects.create(
                        producto=producto,
                        proveedor=proveedor,
                        es_principal=False
                    )
            
            # Guardar cambios en campos legacy si hubo cambios
            if laboratorio_principal or proveedor_principal:
                producto.save()
        
        return producto

class EntradaStockForm(forms.ModelForm):
    class Meta:
        model = EntradaStock
        fields = ['producto', 'cantidad', 'motivo', 'proveedor', 'numero_de_factura', 
                 'orden_de_compra', 'lote', 'fecha_de_vencimiento', 'precio_unitario']
        widgets = {
            'producto': forms.Select(attrs={
                'class': 'form-control',
                'data-stock': '0'  # Atributo para almacenar el stock actual
            }),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control', 
                'min': '1',
                'placeholder': 'Cantidad a ingresar'
            }),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Motivo de la entrada (ej: Compra, Devolución, Ajuste, etc.)'
            }),
            'proveedor': forms.Select(attrs={
                'class': 'form-control'
            }),
            'numero_de_factura': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de factura'
            }),
            'orden_de_compra': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Orden de compra (opcional)'
            }),
            'lote': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de lote (opcional)'
            }),
            'fecha_de_vencimiento': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'precio_unitario': forms.NumberInput(attrs={
                'class': 'form-control', 
                'step': '1',
                'min': '0',
                'placeholder': 'Precio unitario de compra'
            }),
        }
        labels = {
            'producto': 'Producto *',
            'cantidad': 'Cantidad a Ingresar *',
            'motivo': 'Motivo de la Entrada',
            'proveedor': 'Proveedor',
            'numero_de_factura': 'Número de Factura *',
            'orden_de_compra': 'Orden de Compra',
            'lote': 'Lote',
            'fecha_de_vencimiento': 'Fecha de Vencimiento',
            'precio_unitario': 'Precio Unitario de Compra',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Agregar información de stock a las opciones de producto
        for choice in self.fields['producto'].queryset:
            self.fields['producto'].widget.choices.queryset = self.fields['producto'].queryset.select_related().prefetch_related('proveedores')
        
        # Si hay un producto seleccionado en los datos POST, filtrar proveedores
        if 'producto' in self.data:
            try:
                producto_id = int(self.data.get('producto'))
                producto = Producto.objects.get(id=producto_id)
                self.fields['proveedor'].queryset = producto.proveedores.all()
                
                # Si no hay proveedores relacionados, mostrar todos
                if not self.fields['proveedor'].queryset.exists():
                    self.fields['proveedor'].queryset = Proveedor.objects.all()
                    
            except (ValueError, TypeError, Producto.DoesNotExist):
                self.fields['proveedor'].queryset = Proveedor.objects.all()
        elif self.instance.pk and self.instance.producto:
            # Si estamos editando una entrada existente
            self.fields['proveedor'].queryset = self.instance.producto.proveedores.all()
            if not self.fields['proveedor'].queryset.exists():
                self.fields['proveedor'].queryset = Proveedor.objects.all()
        else:
            # Por defecto, mostrar todos los proveedores
            self.fields['proveedor'].queryset = Proveedor.objects.all()

    def clean_cantidad(self):
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad and cantidad <= 0:
            raise forms.ValidationError('La cantidad debe ser mayor a 0.')
        return cantidad

    def clean_precio_unitario(self):
        precio = self.cleaned_data.get('precio_unitario')
        if precio and precio < 0:
            raise forms.ValidationError('El precio no puede ser negativo.')
        return precio