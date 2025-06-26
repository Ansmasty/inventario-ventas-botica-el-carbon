from django.db import models

# Create your models here.

class Laboratorio(models.Model):
    nombre = models.CharField(max_length=200, unique=True)
    direccion = models.CharField(max_length=300, blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    contacto = models.CharField(max_length=200, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Laboratorio'
        verbose_name_plural = 'Laboratorios'
        ordering = ['nombre']

class Proveedor(models.Model):
    nombre = models.CharField(max_length=200, unique=True)
    rut = models.CharField(max_length=20, blank=True, null=True)
    direccion = models.CharField(max_length=300, blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    contacto = models.CharField(max_length=200, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['nombre']

class Producto(models.Model):
    # Campos originales mantenidos
    Nombre = models.CharField(max_length=200)
    Genérico = models.CharField(max_length=200, blank=True)
    Laboratorio = models.CharField(max_length=200, blank=True)  # Campo legacy mantenido
    Proveedor = models.CharField(max_length=200, blank=True)    # Campo legacy mantenido
    Principio_Activo = models.CharField(max_length=200, blank=True)
    Codigo_de_Barras = models.CharField(max_length=200, unique=True)
    Precio = models.DecimalField(max_digits=16, decimal_places=0, default=0)  # Corregido decimal_places
    Stock = models.IntegerField(default=0)
    Stock_Critico = models.IntegerField(default=5)
    Perecedero = models.BooleanField(default=False)
    Fecha_de_Ingreso = models.DateField(null=True, blank=True)
    Fecha_de_Vencimiento = models.DateField(null=True, blank=True)
    Lote = models.CharField(max_length=200, blank=True)
    Numero_de_factura = models.CharField(max_length=200, blank=True)
    Fecha_de_factura = models.DateField(null=True, blank=True)
    Orden_de_compra = models.CharField(max_length=200, blank=True)
    
    # Nuevas relaciones Many-to-Many usando strings para evitar errores de referencia
    laboratorios = models.ManyToManyField('Laboratorio', through='ProductoLaboratorio', related_name='productos', blank=True)
    proveedores = models.ManyToManyField('Proveedor', through='ProductoProveedor', related_name='productos', blank=True)
    
    # Campos de auditoría
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.Nombre

    @property
    def stock_estado(self):
        if self.Stock <= 0:
            return 'sin_stock'
        elif self.Stock <= self.Stock_Critico:
            return 'stock_critico'
        else:
            return 'stock_normal'

    @property
    def laboratorio_principal(self):
        """Retorna el laboratorio principal o el campo legacy"""
        laboratorio_principal = self.laboratorios.filter(productolaboratorio__es_principal=True).first()
        if laboratorio_principal:
            return laboratorio_principal.nombre
        return self.Laboratorio or ''

    @property
    def proveedor_principal(self):
        """Retorna el proveedor principal o el campo legacy"""
        proveedor_principal = self.proveedores.filter(productoproveedor__es_principal=True).first()
        if proveedor_principal:
            return proveedor_principal.nombre
        return self.Proveedor or ''

    @property
    def todos_laboratorios(self):
        """Retorna todos los laboratorios asociados"""
        return self.laboratorios.all()

    @property
    def todos_proveedores(self):
        """Retorna todos los proveedores asociados"""
        return self.proveedores.all()

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['Nombre']

class ProductoLaboratorio(models.Model):
    """Tabla intermedia para la relación Producto-Laboratorio"""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    laboratorio = models.ForeignKey(Laboratorio, on_delete=models.CASCADE)
    es_principal = models.BooleanField(default=False)
    fecha_asociacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        unique_together = ('producto', 'laboratorio')
        verbose_name = 'Producto-Laboratorio'
        verbose_name_plural = 'Productos-Laboratorios'
        ordering = ['-es_principal', 'fecha_asociacion']

    def __str__(self):
        return f"{self.producto.Nombre} - {self.laboratorio.nombre}"

class ProductoProveedor(models.Model):
    """Tabla intermedia para la relación Producto-Proveedor"""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    proveedor = models.ForeignKey(Proveedor, on_delete=models.CASCADE)
    es_principal = models.BooleanField(default=False)
    precio_compra = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    fecha_asociacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        unique_together = ('producto', 'proveedor')
        verbose_name = 'Producto-Proveedor'
        verbose_name_plural = 'Productos-Proveedores'
        ordering = ['-es_principal', 'fecha_asociacion']

    def __str__(self):
        return f"{self.producto.Nombre} - {self.proveedor.nombre}"

class EntradaStock(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='entradas')
    cantidad = models.IntegerField()
    fecha = models.DateField(auto_now_add=True)
    motivo = models.TextField(blank=True, null=True)
    proveedor = models.ForeignKey(Proveedor, on_delete=models.SET_NULL, null=True, blank=True)
    numero_de_factura = models.CharField(max_length=200)
    orden_de_compra = models.CharField(max_length=200, blank=True, null=True)
    lote = models.CharField(max_length=200, blank=True, null=True)
    fecha_de_vencimiento = models.DateField(null=True, blank=True)
    fecha_de_ingreso = models.DateField(auto_now_add=True)
    precio_unitario = models.DecimalField(max_digits=16, decimal_places=0, default=0)
    precio_total = models.DecimalField(max_digits=16, decimal_places=0, default=0)

    def save(self, *args, **kwargs):
        # Calcular precio total
        if not self.precio_total:
            self.precio_total = self.cantidad * self.precio_unitario
        
        # Guardar la entrada
        super().save(*args, **kwargs)
        
        # Actualizar el stock del producto
        self.producto.Stock += self.cantidad
        self.producto.save()

    def __str__(self):
        return f"Entrada de Stock - Producto: {self.producto.Nombre} - Cantidad: {self.cantidad} - Fecha: {self.fecha}"

    class Meta:
        verbose_name = 'Entrada de Stock'
        verbose_name_plural = 'Entradas de Stock'
        ordering = ['-fecha']